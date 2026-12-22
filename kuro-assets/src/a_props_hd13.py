"""Props HD batch 13 (makjang drama & news): funeral altar (incense smoke, candles flicker), press-conference podium (camera flashes),
bill-counting machine (bills flip), handcuffs (cuff swings), TV news desk (screens glow), photo line (flash bursts), shattering vase (shards fly),
water-throw glass (water arc & droplets), kimchi slap (leaf swings), cash envelope (bills fan out), DNA test result (sheet unfolds), pregnancy test (lines appear).
All money/brands are fictional (KURO).  run: python3 a_props_hd13.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector, Euler
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass,
                         M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E
from a_props_hd3 import _tex
from a_props_hd5 import puffs
from a_props_hd8 import blob

CJKF = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
def F(sz): return ImageFont.truetype(CJKF, sz)

def cjk(name, s, size, loc, m, parent, depth=.0004, rot=(math.pi / 2, 0, 0)):
    cu = bpy.data.curves.new(name + '_crv', 'FONT'); cu.body = s; cu.size = size; cu.extrude = depth; cu.align_x = 'CENTER'
    cu.font = bpy.data.fonts.load(CJKF, check_existing=True)
    t = bpy.data.objects.new(name + '_crv', cu); bpy.context.scene.collection.objects.link(t)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(t, do_unlink=True)
    o = bpy.data.objects.new(name, me); link(o, parent); o.location = loc; o.rotation_euler = rot
    me.materials.clear(); me.materials.append(m)
    return o

def card(name, w, h, loc, m, parent, rot=(math.pi / 2, 0, 0), t=0.0):
    """textured rectangle (UV 0..1) in its local XY plane; t>0 makes it a thin slab"""
    if t <= 0:
        o = mesh_obj(name, [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], m, parent)
        uvl = o.data.uv_layers.new()
        for i, uv in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uvl.data[i].uv = uv
    else:
        o = mesh_obj(name, [(-w / 2, -h / 2, t / 2), (w / 2, -h / 2, t / 2), (w / 2, h / 2, t / 2), (-w / 2, h / 2, t / 2),
                            (-w / 2, -h / 2, -t / 2), (w / 2, -h / 2, -t / 2), (w / 2, h / 2, -t / 2), (-w / 2, h / 2, -t / 2)],
                     [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], m, parent)
        uvl = o.data.uv_layers.new()
        for poly in o.data.polygons:
            for li in poly.loop_indices:
                co = o.data.vertices[o.data.loops[li].vertex_index].co; uvl.data[li].uv = (co.x / w + .5, co.y / h + .5)
    o.location = loc; o.rotation_euler = rot
    return o

# ---------------------------------------------------------------- textures
def _bill(im, d):
    W, H = im.size
    d.rectangle([0, 0, W, H], fill=(232, 212, 150))
    for i in range(0, W, 6): d.line([(i, 0), (i - 120, H)], fill=(222, 198, 132))
    d.rectangle([12, 12, W - 12, H - 12], outline=(140, 100, 40), width=6)
    for k in range(14): d.ellipse([W * .62 - k * 6, H * .5 - 120 + k * 3, W * .62 + 160 - k * 2, H * .5 + 120 - k * 3], outline=(200, 160, 90), width=2)
    d.ellipse([W * .7, H * .2, W * .9, H * .8], fill=(222, 190, 120), outline=(140, 100, 40), width=4)
    d.text((40, 30), 'KURO BANK', font=F(44), fill=(110, 70, 20)); d.text((40, H - 110), '50,000 KURO', font=F(70), fill=(110, 70, 20))
    d.text((W - 210, 40), '50000', font=F(50), fill=(110, 70, 20))
def _dna(im, d):
    W, H = im.size
    d.rectangle([0, 0, W, H], fill=(252, 252, 248))
    d.rectangle([0, 0, W, 130], fill=(30, 70, 140)); d.text((50, 35), 'KURO 유전자 검사센터', font=F(56), fill=(255, 255, 255))
    d.text((W / 2 - 250, 180), '친자 확인 검사 결과서', font=F(64), fill=(20, 20, 20))
    for i, (a, b) in enumerate((('의뢰인', '김 ○ ○'), ('대상자', '이 ○ ○'), ('검사일', '2027. 01. 05'), ('검사 방법', 'STR 유전자 좌위 24개 분석'))):
        y = 300 + i * 70; d.text((80, y), a, font=F(36), fill=(60, 60, 60)); d.text((330, y), b, font=F(36), fill=(20, 20, 20)); d.line([(70, y + 55), (W - 70, y + 55)], fill=(200, 200, 200), width=2)
    for r in range(10):
        y = 620 + r * 46; d.text((90, y), f'D{r + 3}S{1100 + r * 37}', font=F(26), fill=(70, 70, 70))
        for c in range(3): d.text((360 + c * 220, y), f'{8 + (r * 7 + c * 3) % 9}, {10 + (r * 5 + c) % 7}', font=F(26), fill=(70, 70, 70))
    d.rectangle([70, 1110, W - 70, 1290], fill=(255, 246, 170))
    d.text((100, 1130), '친자 관계 확률', font=F(44), fill=(20, 20, 20)); d.text((100, 1190), '99.99 %', font=F(80), fill=(200, 20, 30))
    d.text((W - 430, 1205), '(친자 관계 성립)', font=F(40), fill=(200, 20, 30))
    d.ellipse([W - 260, H - 260, W - 80, H - 80], outline=(200, 30, 30), width=8); d.text((W - 225, H - 195), 'KURO', font=F(44), fill=(200, 30, 30))
def _news(im, d):
    W, H = im.size
    for y in range(H): d.line([(0, y), (W, y)], fill=(10, 30 + y * 40 // H, 80 + y * 80 // H))
    d.rectangle([0, H - 170, W, H - 60], fill=(200, 20, 30)); d.text((40, H - 160), '속보', font=F(80), fill=(255, 255, 255))
    d.text((260, H - 150), 'KURO 그룹 회장 기자회견', font=F(64), fill=(255, 255, 255))
    d.rectangle([0, H - 60, W, H], fill=(20, 20, 30)); d.text((30, H - 52), 'KURO NEWS 24  ·  13:42  ·  코스피 2,700선 회복', font=F(36), fill=(230, 230, 230))
    d.text((W - 300, 30), 'KURO NEWS', font=F(56), fill=(255, 255, 255))
    for k in range(6): d.line([(80 + k * 40, 200), (480 + k * 120, 650)], fill=(40, 90, 170), width=3)
def _backdrop(im, d):
    W, H = im.size
    d.rectangle([0, 0, W, H], fill=(20, 30, 60))
    for r in range(4):
        for c in range(4):
            x, y = 40 + c * W / 4, 40 + r * H / 4
            d.text((x, y), 'KURO', font=F(70), fill=(230, 200, 120)); d.text((x, y + 80), 'GROUP', font=F(40), fill=(180, 190, 220))

# ================================================================ 1. funeral altar
def funeral_altar(rt):
    white = mat('FA_Mum', 0xf6f6ee, 0, .7, ntex='carpet_gray_nrm.jpg', nstr=1.5)
    yellow = mat('FA_MumY', 0xf2d86a, 0, .7, ntex='carpet_gray_nrm.jpg', nstr=1.5)
    rbox('table', (1.6, .6, .05), (0, 0, .78), mat('FA_Cloth', 0xf6f6f2, 0, .8, ntex='fabric_gray_nrm.jpg'), rt, .01)
    rbox('table_skirt', (1.62, .62, .76), (0, 0, .38), mat('FA_Cloth', 0xf6f6f2, 0, .8, ntex='fabric_gray_nrm.jpg'), rt, .01)
    # tiered flower wall behind the portrait
    rnd = random.Random(1)
    for tier in range(4):
        z = .9 + tier * .28; w = 1.5 - tier * .25
        rbox(f'tier{tier}', (w, .18, .26), (0, .35 + tier * .05, z), mat('FA_Base', 0xe8e8e0, 0, .9), rt, .04)
        n = int(w / .07)
        for k in range(n):
            x = -w / 2 + .035 + k * .07
            for j in range(2):
                sphere(f'mum{tier}{k}{j}', .036, (x + rnd.uniform(-.01, .01), .27 + tier * .05 - j * .02, z + .06 + j * .07), yellow if (k + tier) % 9 == 4 else white, rt, 14, 10, (1, .7, 1))
    # portrait with black ribbon
    rbox('frame', (.38, .04, .48), (0, .12, 1.2), M_blackgloss(), rt, .01)
    card('photo', .32, .42, (0, .098, 1.2), mat('FA_Photo', 0x9a9a98, 0, .4), rt)
    sculpt('silhouette', [E((0, .095, 1.26), 1, (.07, .01, .09)), E((0, .095, 1.08), 1, (.13, .01, .08))], rt, mat('FA_Sil', 0x3a3a3a, 0, .5), .004, uv=.1)
    for s in (-1, 1): rbox(f'ribbon{s}', (.05, .006, .34), (s * .13, .094, 1.32), M_blackmatte(), rt, .002, 2, (0, s * .78, 0))
    # incense burner, candles, offering bowls
    lathe('incense_bowl', [(0, 0), (.05, 0), (.07, .05), (.068, .055), (.0, .05)], (0, -.18, .805), mat('FA_Brass', 0xb8902a, 1, .3), rt, 32)
    cyl('ash', .066, .005, (0, -.18, .85), mat('FA_Ash', 0x8a8a88, 0, .95, ntex='sand_nrm.jpg', nstr=2), rt, 32)
    tips = []
    for k in range(3):
        a = -.15 + k * .15
        stick(f'incense{k}', (a * .2, -.18, .85), (a * .6, -.18 + a * .1, 1.08), .0015, mat('FA_Stick', 0x6a2a14, 0, .8), rt, 4)
        sphere(f'incense_tip{k}', .003, (a * .6, -.18 + a * .1, 1.08), M_glow('FA_Ember', 0xff5a1a, 8), rt, 8, 6)
        tips.append((a * .6, -.18 + a * .1, 1.085))
    for i, tp in enumerate(tips):
        sm = puffs(rt, tp, 5, 3.0, .35, .02, f'smoke{i}_', t0=i * .4, spread=.04)
    flames = []
    for s in (-1, 1):
        lathe(f'candle_holder{s}', [(0, 0), (.05, 0), (.03, .02), (.015, .15), (.04, .17), (.04, .18), (0, .18)], (s * .55, -.1, .805), mat('FA_Brass', 0xb8902a, 1, .3), rt, 32)
        cyl(f'candle{s}', .025, .2, (s * .55, -.1, .985), mat('FA_Wax', 0xf6f2ea, 0, .5, transm=.2), rt, 24)
        f = node(f'flame{s}', rt, (s * .55, -.1, 1.2))
        sphere(f'flame_m{s}', .012, (0, 0, .015), M_glow('FA_Flame', 0xffb84a, 12), f, 12, 8, (1, 1, 2.2))
        flames.append(f)
    for k, c in enumerate((0xc8282a, 0xf2c21a, 0x6a9a3a)):
        lathe(f'offering{k}', [(0, 0), (.04, 0), (.06, .03), (0, .03)], (-.3 + k * .3 + (.0 if k != 1 else .0), .1 - .3, .805), mat('FA_Bowl', 0xf6f6f2, 0, .2, coat=.6), rt, 24)
        for j in range(4): sphere(f'fruit{k}{j}', .025, (-.3 + k * .3 + (j % 2 - .5) * .03, -.2 + (j // 2 - .5) * .03, .85 + (j // 3) * .03), mat(f'FA_Fruit{k}', c, 0, .3, coat=.5), rt, 14, 10)
    rbox('chrysanthemum_tray', (.5, .2, .02), (.0, -.42, .78), mat('FA_Tray', 0x1a1a1a, 0, .3), rt, .005)
    for k in range(9): sphere(f'tribute{k}', .03, (-.2 + k * .05, -.42, .8), white, rt, 12, 8, (1, 1, .6))
    for s in (-1, 1):   # standing condolence wreaths
        stick(f'wreath_leg{s}', (s * 1.1, .1, 0), (s * 1.1, .1, 1.3), .012, M_satin(), rt, 6)
        torus(f'wreath{s}', .25, .045, (s * 1.1, .1, 1.5), mat('FA_Leaf', 0x2a5a2a, 0, .6), rt, 32, 10, (math.pi / 2, 0, 0))
        for k in range(28):
            a = 2 * math.pi * k / 28
            for j, rr in enumerate((.21, .29)):
                sphere(f'wreath_mum{s}{k}{j}', .032, (s * 1.1 + math.cos(a + j * .11) * rr, .07, 1.5 + math.sin(a + j * .11) * rr), yellow if (k + j) % 7 == 0 else white, rt, 12, 8, (1, .6, 1))
        rbox(f'wreath_ribbon{s}', (.06, .005, .7), (s * 1.1, .03, 1.1), mat('FA_Ribbon', 0xf6f6f2, 0, .6), rt, .002)
        cjk(f'wreath_txt{s}', '삼가 고인의\n명복을 빕니다', .028, (s * 1.1, .025, 1.3), M_blackmatte(), rt, .0004)
    D = 3.0
    for k, f in enumerate(flames):
        clip(f, 'mourn', 'scale', [(i * .15, (1 + .1 * math.sin(i * 2.1 + k), 1, 1 + .18 * math.sin(i * 3.3 + k))) for i in range(21)])

# ================================================================ 2. press conference
def press_conference(rt):
    bd = mat('PC_Backdrop', 0xffffff, 0, .6, tex=_tex('hd_backdrop.jpg', (1200, 700), _backdrop))
    card('backdrop', 3.0, 1.75, (0, .6, 1.3), bd, rt, (math.pi / 2, 0, 0), .04)
    for s in (-1, 1): stick(f'backdrop_leg{s}', (s * 1.45, .62, 0), (s * 1.45, .62, .45), .02, M_satin(), rt, 8)
    rbox('podium', (.7, .45, 1.05), (0, 0, .525), mat('PC_Wood', 0x2a1a10, 0, .3, coat=.6, tex='wood_walnut_col.jpg'), rt, .015)
    rbox('podium_top', (.76, .5, .04), (0, -.02, 1.07), mat('PC_Wood', 0x2a1a10, 0, .3, coat=.6, tex='wood_walnut_col.jpg'), rt, .01, 3, (-.12, 0, 0))
    rbox('podium_plate', (.4, .01, .14), (0, -.227, .75), M_gold(), rt, .004)
    text_mesh('podium_logo', 'KURO', .07, (0, -.234, .725), M_blackgloss(), rt, .0008)
    # bouquet of station microphones with coloured cubes
    cols = [0xd81a1a, 0x1a4ad8, 0xf2c21a, 0x1a8a4a, 0xf2f2f2, 0x8a1ad8, 0xf28a1a, 0x1a1a1a, 0x1ac8d8]
    for k, c in enumerate(cols):
        a = -.9 + k * .22
        base = Vector((math.sin(a) * .03, -.17, 1.1)); tip = Vector((math.sin(a) * .16, -.3 - .04 * math.cos(a * 2), 1.32 + .04 * (k % 2)))
        stick(f'mic_stem{k}', base, tip, .006, M_blackmatte(), rt, 8)
        d = (tip - base).normalized()
        sphere(f'mic_head{k}', .022, tip + d * .02, mat('PC_Grille', 0x2a2a2a, .6, .5, ntex='carpet_gray_nrm.jpg', nstr=2), rt, 16, 10, (1, 1, 1.3))
        cube = rbox(f'mic_flag{k}', (.05, .05, .05), tuple(tip - d * .05), mat(f'PC_Flag{k}', c, 0, .3, coat=.4), rt, .006)
        text_mesh(f'mic_txt{k}', ['KBN', 'MBK', 'SBK', 'YTK', 'JTK', 'KTV', 'NEO', 'CHN', 'KRO'][k], .014, (tip.x - d.x * .05, tip.y - d.y * .05 - .026, tip.z - d.z * .05 - .006), mat('PC_FlagTxt', 0xffffff if c not in (0xf2f2f2, 0xf2c21a) else 0x1a1a1a, 0, .4), rt, .0003)
    lathe('water_glass', [(0, 0), (.03, 0), (.034, .1), (.032, .1), (.028, .003), (0, .003)], (.26, -.05, 1.09), M_glass(), rt, 24)
    rbox('statement', (.21, .29, .002), (-.15, -.02, 1.1), M_paper(), rt, .001, 1, (-.12, 0, .1))
    # camera flashes from the press pool (glow planes that pop)
    flashes = []
    for k in range(6):
        fl = node(f'flash{k}', rt, (-1.3 + k * .52, -2.0, 1.4 + (k % 3) * .15)); fl.scale = (.001, .001, .001)
        sphere(f'flash_m{k}', .06, (0, 0, 0), M_glow('PC_Flash', 0xffffff, 40), fl, 12, 8)
        flashes.append(fl)
    D = 2.4
    rnd = random.Random(7)
    for k, fl in enumerate(flashes):
        t = rnd.uniform(.1, 2.0)
        clip(fl, 'flash', 'scale', [(0, (.001,) * 3), (t, (.001,) * 3), (t + .03, (1, 1, 1)), (t + .1, (.001,) * 3), (D, (.001,) * 3)])

# ================================================================ 3. bill counter
def money_counter(rt):
    bill = mat('MC_Bill', 0xffffff, 0, .7, tex=_tex('hd_kuro_bill.jpg', (900, 420), _bill))
    body = mat('MC_Body', 0xe8e8e4, 0, .35, coat=.4)
    rbox('body', (.3, .26, .14), (0, 0, .07), body, rt, .02)
    rbox('hopper', (.2, .1, .06), (0, .08, .17), body, rt, .01, 3, (.5, 0, 0))
    rbox('stacker', (.2, .1, .05), (0, -.12, .06), M_blackgloss(), rt, .01)
    rbox('display', (.12, .004, .04), (0, -.131, .11), mat('MC_LCD', 0x0a1a0a, 0, .2, emit=0x3aff6a, emit_s=.6), rt, .002)
    text_mesh('display_num', '100', .022, (0, -.134, .1), M_glow('MC_Num', 0x6aff8a, 6), rt, .0003)
    for k in range(4): cyl(f'key{k}', .008, .004, (.08 + (k % 2) * .025, -.12 + (k // 2) * .025, .14), mat('MC_Key', [0x1ac84a, 0xd81a1a, 0x1a6ad8, 0xc8c8c8][k], 0, .3), rt, 16)
    text_mesh('brand', 'KURO', .025, (-.08, -.131, .11), M_blackgloss(), rt, .0004)
    # bills in the hopper feeding through, stack growing
    for k in range(12): card(f'hopper_bill{k}', .15, .07, (0, .1 + k * .0006 * 0, .19 + k * .0012), bill, rt, (.5, 0, 0), .0006)
    flippers = []
    for k in range(10):
        b = node(f'flip{k}', rt, (0, .02, .14))
        card(f'flip_bill{k}', .15, .07, (0, -.035, 0), bill, b, (0, 0, 0), .0006)
        flippers.append(b)
    st = node('stack', rt, (0, -.12, .085)); st.scale = (1, 1, .1)
    card('stack_block', .15, .07, (0, 0, .0), bill, st, (0, 0, 0), .04)
    # banded bundles beside it
    for k in range(4):
        bx = node(f'bundle{k}', rt, (.28 + (k % 2) * .17, -.05 + (k // 2) * .09, .01 + (k // 2) * 0), (0, 0, .1 * k))
        card(f'bundle_m{k}', .15, .07, (0, 0, .01), bill, bx, (0, 0, 0), .02)
        rbox(f'band{k}', (.03, .072, .021), (0, 0, .01), mat('MC_Band', 0xf6f2e6, 0, .6), bx, .001)
    D = 1.5
    for k, b in enumerate(flippers):
        t0 = k * .13
        clip(b, 'count', 'rotation_euler', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + .12, (math.pi * .9, 0, 0)), (D, (math.pi * .9, 0, 0))])
    clip(st, 'count', 'scale', [(0, (1, 1, .1)), (D, (1, 1, 1))])

# ================================================================ 4. handcuffs
def handcuffs(rt):
    st = mat('HC_Steel', 0xc8ccd2, 1, .22, rtex='brushed_rgh.jpg')
    rbox('table', (.6, .4, .03), (0, 0, .015), mat('HC_Table', 0x5a5a5e, .5, .45, ntex='rough_metal.jpg'), rt, .005)
    def cuff(name, parent, loc, rot, open_=0.0):
        c = node(name, parent, loc, rot)
        rbox(name + '_box', (.04, .025, .022), (0, 0, 0), st, c, .006)
        torus(name + '_fixed', .038, .0055, (0, .045, 0), st, c, 32, 8, (0, 0, 0), arc=math.pi * 1.05, a0=-math.pi * .02 + math.pi)
        sw = node(name + '_swing', c, (0, .045 - .038, 0))
        torus(name + '_jaw', .038, .005, (0, .038, 0), st, sw, 32, 8, (0, 0, 0), arc=math.pi * .95, a0=0)
        for k in range(6): rbox(f'{name}_tooth{k}', (.004, .003, .006), (math.cos(k * .3) * .033, .038 + math.sin(k * .3) * .033, 0), st, sw, .001)
        cyl(name + '_keyhole', .004, .003, (0, -.0, .011), M_blackmatte(), c, 12)
        return c, sw
    c1, s1 = cuff('cuff_a', rt, (-.07, 0, .045), (math.pi / 2 - .3, 0, .2))
    c2, s2 = cuff('cuff_b', rt, (.08, .02, .045), (math.pi / 2 - .2, 0, -.3))
    pts = [Vector((-.07, -.015, .045)), Vector((-.03, -.04, .035)), Vector((.03, -.04, .035)), Vector((.08, -.01, .045))]
    for i in range(6):
        p = pts[0].lerp(pts[-1], i / 5) + Vector((0, -.025 * math.sin(i / 5 * math.pi), -.01 * math.sin(i / 5 * math.pi)))
        torus(f'chain{i}', .008, .0022, tuple(p), st, rt, 16, 6, (0, math.pi / 2 if i % 2 else 0, .2 * i))
    rbox('key', (.04, .008, .002), (.18, -.08, .031), st, rt, .001, 1, (0, 0, .5))
    torus('key_ring', .01, .002, (.16, -.095, .031), st, rt, 16, 4)
    rbox('badge', (.07, .09, .006), (-.18, .1, .033), M_gold(), rt, .02)
    text_mesh('badge_txt', 'POLICE', .012, (-.18, .1, .037), M_blackgloss(), rt, .0003, (0, 0, 0))
    rbox('folder', (.22, .3, .008), (.1, .12, .034), mat('HC_Folder', 0xc8a878, 0, .8), rt, .002, 2, (0, 0, -.15))
    D = 1.0
    clip(s1, 'snap', 'rotation_euler', [(0, (0, 0, -1.3)), (.4, (0, 0, -1.3)), (.55, (0, 0, .05)), (.62, (0, 0, 0)), (D, (0, 0, 0))])
    s2.rotation_euler = (0, 0, -.4)
    rest(1.0)

# ================================================================ 5. news desk
def news_desk(rt):
    nm = mat('ND_Screen', 0xffffff, 0, .2, tex=_tex('hd_news.jpg', (1280, 720), _news), emit_tex=True, emit_s=1.2)
    desk_m = mat('ND_Desk', 0x1a2a4a, .3, .2, coat=.8)
    loft_secs = []
    verts, faces = [], []
    # curved anchor desk (arc), top panel and glowing strip
    N = 24
    for i in range(N + 1):
        a = -.7 + 1.4 * i / N; R = 1.6
        x, y = math.sin(a) * R, -math.cos(a) * R + 1.6
        for z in (0, .74): verts.append((x, y, z))
        for z in (0, .74): verts.append((x * .82, (y - 1.6) * .82 + 1.6 + .0, z))
    for i in range(N):
        a = i * 4; b = (i + 1) * 4
        faces += [(a, b, b + 1, a + 1), (a + 3, b + 3, b + 2, a + 2), (a + 1, b + 1, b + 3, a + 3)]
    dk = mesh_obj('desk', verts, faces, desk_m, rt, smooth=True); solidify(dk, .02); uv_box(dk, .5)
    for i in range(N):
        a = -.7 + 1.4 * (i + .5) / N
        rbox(f'glow_strip{i}', (.14, .01, .03), (math.sin(a) * 1.61, -math.cos(a) * 1.61 + 1.6, .6), M_glow('ND_Blue', 0x3aa8ff, 6), rt, .004, 1, (0, 0, a))
    text_mesh('desk_logo', 'KURO NEWS', .09, (0, -.025, .3), M_glow('ND_Logo', 0xffffff, 3), rt, .001)
    # big video wall + two side screens
    card('video_wall', 3.2, 1.8, (0, 1.8, 1.5), nm, rt, (math.pi / 2, 0, 0), .04)
    rbox('wall_frame', (3.3, .05, 1.9), (0, 1.84, 1.5), M_blackgloss(), rt, .01)
    for s in (-1, 1):
        card(f'side_screen{s}', 1.0, .6, (s * 2.1, 1.2, 1.3), nm, rt, (math.pi / 2, 0, -s * .5), .03)
    # anchor props: script, mug, tablet, chairs
    rbox('script', (.21, .29, .004), (-.25, .05, .765), M_paper(), rt, .001, 1, (0, 0, .1))
    lathe('mug', [(0, 0), (.035, 0), (.04, .1), (0, .1)], (.35, .08, .76), mat('ND_Mug', 0xf6f6f2, 0, .3, coat=.6), rt, 24, close_top=False)
    rbox('tablet', (.17, .24, .008), (.1, .1, .766), M_blackgloss(), rt, .008)
    for s in (-1, 1):
        ch = node(f'chair{s}', rt, (s * .5, .55, 0))
        rbox(f'seat{s}', (.5, .5, .1), (0, 0, .5), mat('ND_Leather', 0x1a1a1a, 0, .4, coat=.3, ntex='leather_black_nrm.jpg'), ch, .04)
        rbox(f'back{s}', (.5, .1, .6), (0, .22, .85), mat('ND_Leather', 0x1a1a1a, 0, .4, coat=.3), ch, .05)
        stick(f'col{s}', (0, 0, .1), (0, 0, .45), .03, M_satin(), ch, 12)
        lathe(f'base{s}', [(0, 0), (.3, 0), (.28, .03), (0, .05)], (0, 0, 0), M_satin(), ch, 5)
    for k in range(3):   # studio light rigs
        stick(f'truss{k}', (-1.6 + k * 1.6, -1.5, 0), (-1.6 + k * 1.6, -1.5, 2.6), .03, M_satin(), rt, 8)
        cyl(f'softbox{k}', .18, .3, (-1.6 + k * 1.6, -1.5, 2.5), M_blackmatte(), rt, 4, r2=.12, rot=(-math.pi / 2 - .4, 0, math.pi / 4))

# ================================================================ 6. photo line
def photo_line(rt):
    rbox('carpet', (3.0, 1.2, .01), (0, 0, .005), mat('PL_Carpet', 0xa81a1a, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=1.5), rt, .004)
    tape = mat('PL_Tape', 0xf2c21a, 0, .5)
    rbox('photo_mark', (.4, .04, .003), (0, 0, .011), tape, rt, .001); rbox('photo_mark2', (.04, .4, .003), (0, 0, .011), tape, rt, .001)
    for k in range(5):
        x = -1.4 + k * .7
        lathe(f'post_base{k}', [(0, 0), (.15, 0), (.15, .02), (.03, .05), (0, .05)], (x, -.7, 0), M_chrome(), rt, 32)
        stick(f'post{k}', (x, -.7, .05), (x, -.7, .95), .025, M_chrome(), rt, 16)
        sphere(f'post_top{k}', .035, (x, -.7, .97), M_chrome(), rt, 16, 10)
        if k < 4:
            pts = [Vector((x, -.7, .9)), Vector((x + .35, -.7, .7)), Vector((x + .7, -.7, .9))]
            tube(f'rope{k}', pts, .018, mat('PL_Velvet', 0x6a0a1a, 0, .7, ntex='carpet_gray_nrm.jpg', nstr=2), rt, 10)
    # reporters' cameras on tripods with speedlights that fire
    flashes = []
    rnd = random.Random(3)
    for k in range(6):
        x = -1.3 + k * .52; y = -1.4 - (k % 2) * .3
        tp = node(f'tripod{k}', rt, (x, y, 0), (0, 0, rnd.uniform(-.25, .25)))
        for j in range(3):
            a = 2 * math.pi * j / 3; stick(f'tri_leg{k}{j}', (math.cos(a) * .25, math.sin(a) * .25, 0), (0, 0, 1.45), .012, M_blackmatte(), tp, 6)
        rbox(f'cam_body{k}', (.14, .09, .1), (0, 0, 1.52), M_blackmatte(), tp, .015)
        cyl(f'cam_lens{k}', .04, .14, (0, .045, 1.52), M_blackgloss(), tp, 24, rot=(math.pi / 2 * -1, 0, 0))
        cyl(f'cam_lens_end{k}', .045, .02, (0, .17, 1.52), M_blackmatte(), tp, 24, rot=(-math.pi / 2, 0, 0))
        rbox(f'speedlite{k}', (.06, .05, .08), (0, .0, 1.62), M_blackmatte(), tp, .008)
        fl = node(f'flash{k}', tp, (0, .03, 1.62)); fl.scale = (.001,) * 3
        rbox(f'flash_m{k}', (.06, .02, .05), (0, 0, 0), M_glow('PL_Flash', 0xffffff, 60), fl, .004)
        sphere(f'flash_bloom{k}', .12, (0, .05, 0), mat('PL_Bloom', 0xffffff, 0, .9, alpha=.15, emit=0xffffff, emit_s=8), fl, 12, 8)
        flashes.append(fl)
    sign = node('sign', rt, (1.3, .5, 0))
    stick('sign_pole', (0, 0, 0), (0, 0, 1.2), .02, M_chrome(), sign, 8)
    rbox('sign_board', (.5, .02, .3), (0, 0, 1.35), mat('PL_Sign', 0x1a1a1a, 0, .4), sign, .01)
    cjk('sign_txt', '포토라인', .09, (0, -.012, 1.32), mat('PL_White', 0xffffff, 0, .4), sign, .001)
    D = 2.0
    for k, fl in enumerate(flashes):
        ts = sorted(rnd.uniform(.05, 1.9) for _ in range(2))
        keys = [(0, (.001,) * 3)]
        for t in ts: keys += [(t, (.001,) * 3), (t + .03, (1, 1, 1)), (t + .08, (.001,) * 3)]
        keys.append((D, (.001,) * 3))
        keys = sorted(dict(keys).items())
        clip(fl, 'flash', 'scale', keys)

# ================================================================ 7. shattering vase
def shattering_vase(rt):
    prof = [(.0, 0), (.07, 0), (.1, .05), (.14, .15), (.15, .24), (.12, .33), (.06, .4), (.05, .46), (.07, .5)]
    def r_at(z):
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            if z0 <= z <= z1: return r0 + (r1 - r0) * (z - z0) / max(1e-6, z1 - z0)
        return prof[-1][0]
    porc = mat('SV_Porcelain', 0xf6f6f2, 0, .12, coat=1)
    blue = mat('SV_Blue', 0x1a3a8a, 0, .15, coat=1)
    rbox('pedestal', (.4, .4, .9), (0, 0, .45), mat('SV_Marble', 0xf2f0ec, 0, .2, coat=.6, ntex='stone_gray_nrm.jpg', nstr=.3), rt, .01)
    NA, NZ = 8, 5
    rnd = random.Random(4)
    shards = []
    for i in range(NA):
        for j in range(NZ):
            a0, a1 = 2 * math.pi * i / NA, 2 * math.pi * (i + 1) / NA
            z0, z1 = .02 + .48 * j / NZ, .02 + .48 * (j + 1) / NZ
            am, zm = (a0 + a1) / 2, (z0 + z1) / 2
            cen = Vector((math.cos(am) * r_at(zm), math.sin(am) * r_at(zm), zm))
            sh = node(f'shard{i}_{j}', rt, (cen.x, cen.y, cen.z + .9))
            verts, faces = [], []
            SA, SZ = 4, 3
            jit = lambda: rnd.uniform(-.012, .012)
            for u in range(SA + 1):
                for v in range(SZ + 1):
                    a = a0 + (a1 - a0) * u / SA; z = z0 + (z1 - z0) * v / SZ
                    if u in (0, SA) and 0 < v < SZ: z += jit()
                    r = r_at(z)
                    verts.append((math.cos(a) * r - cen.x, math.sin(a) * r - cen.y, z - cen.z))
            for u in range(SA):
                for v in range(SZ):
                    a = u * (SZ + 1) + v; faces.append((a, a + SZ + 1, a + SZ + 2, a + 1))
            o = mesh_obj(f'shard_m{i}_{j}', verts, faces, blue if (j == 2 or (i + j) % 5 == 0) else porc, sh, smooth=True)
            solidify(o, .006, 0)
            shards.append((sh, cen))
    D = 2.0
    T0 = .4
    for k, (sh, cen) in enumerate(shards):
        out = Vector((cen.x, cen.y, 0)).normalized()
        v = out * rnd.uniform(.6, 1.2) + Vector((0, 0, rnd.uniform(.4, 1.4)))
        p0 = Vector((cen.x, cen.y, cen.z + .9))
        keys = [(0, tuple(p0)), (T0, tuple(p0))]
        rk = [(0, (0, 0, 0)), (T0, (0, 0, 0))]
        spin = Vector((rnd.uniform(-8, 8), rnd.uniform(-8, 8), rnd.uniform(-8, 8)))
        landed = False
        for s in range(1, 17):
            t = s * .1; T = T0 + t
            if T > D: break
            p = p0 + v * t + Vector((0, 0, -4.9 * t * t))
            if p.z < .01:
                p.z = .01; landed = True
            keys.append((T, tuple(p)))
            rk.append((T, tuple(spin * min(t, .5))))
            if landed:
                keys.append((D, tuple(p))); rk.append((D, tuple(spin * .5))); break
        clip(sh, 'shatter', 'location', keys)
        clip(sh, 'shatter', 'rotation_euler', rk)
    rest(0)

# ================================================================ 8. water throw
def water_throw(rt):
    water = mat('WT_Water', 0xd8f0ff, 0, .02, transm=1.0, ior=1.33)
    rbox('table', (.9, .6, .04), (0, 0, .74), mat('WT_Cloth', 0xf6f2ea, 0, .7, ntex='fabric_gray_nrm.jpg'), rt, .01)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'leg{sx}{sy}', (sx * .4, sy * .25, 0), (sx * .4, sy * .25, .72), .02, M_walnut(), rt, 8)
    lathe('carafe', [(0, 0), (.05, 0), (.06, .12), (.03, .2), (.025, .24), (.03, .25), (0, .25)], (.3, .15, .76), M_glass(), rt, 32, close_top=False)
    cyl('carafe_water', .048, .1, (.3, .15, .765), water, rt, 32)
    rbox('menu', (.15, .22, .004), (-.3, .1, .762), mat('WT_Menu', 0x1a1a1a, 0, .4), rt, .002)
    # glass thrown forward by an (implied) hand: glass node arcs and tilts
    gl = node('glass', rt, (0, 0, .9))
    lathe('glass_m', [(0, 0), (.03, 0), (.036, .12), (.033, .12), (.027, .004), (0, .004)], (0, 0, 0), M_glass(), gl, 32)
    full = node('glass_water', gl, (0, 0, .005))
    cyl('glass_water_m', .028, .09, (0, 0, 0), water, full, 24)
    sculpt('hand', [E((-.06, 0, .06), 1, (.04, .05, .05)), E((-.03, -.03, .07), 1, (.02, .03, .015)), E((-.03, .03, .04), 1, (.03, .015, .012))], gl, mat('WT_Skin', 0xf2c8a8, 0, .45, coat=.2), .003, uv=.05)
    sculpt('sleeve', [E((-.14, 0, .05), 1, (.08, .05, .05))], gl, mat('WT_Sleeve', 0x1a1a1a, 0, .7, ntex='fabric_gray_nrm.jpg'), .004, uv=.1)
    # water arc made of blobs that stream out
    rnd = random.Random(9)
    blobs = []
    for k in range(18):
        b = node(f'water{k}', rt, (0, 0, .95)); b.scale = (.001,) * 3
        blob(f'water_m{k}', .018 + rnd.uniform(0, .015), (0, 0, 0), water, b, k, .4, 2, (1.6, 1, 1))
        blobs.append(b)
    D = 1.6
    clip(gl, 'throw', 'location', [(0, (0, 0, .9)), (.25, (-.05, 0, .95)), (.45, (.15, 0, 1.15)), (.7, (.2, 0, 1.2)), (D, (.2, 0, 1.2))])
    clip(gl, 'throw', 'rotation_euler', [(0, (0, 0, 0)), (.25, (0, -.2, 0)), (.45, (0, 1.4, 0)), (.7, (0, 1.7, 0)), (D, (0, 1.6, 0))])
    clip(full, 'throw', 'scale', [(0, (1, 1, 1)), (.4, (1, 1, 1)), (.55, (1, 1, .05)), (D, (1, 1, .05))])
    for k, b in enumerate(blobs):
        t0 = .4 + k * .012
        v = Vector((2.4 + rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), 1.2 + rnd.uniform(-.4, .4)))
        p0 = Vector((.22, 0, 1.25))
        keys = [(0, tuple(p0)), (t0, tuple(p0))]
        for s in range(1, 9):
            t = s * .1
            if t0 + t > D: break
            keys.append((t0 + t, tuple(p0 + v * t + Vector((0, 0, -4.9 * t * t)))))
        clip(b, 'throw', 'location', keys)
        clip(b, 'throw', 'scale', [(0, (.001,) * 3), (t0, (.001,) * 3), (t0 + .05, (1, 1, 1)), (D, (1, 1, 1))])
    rest(.75)

# ================================================================ 9. kimchi slap
def kimchi_slap(rt):
    red = mat('KS_Kimchi', 0xffffff, 0, .35, tex='kimchi_col.jpg', ntex='kimchi_nrm.jpg', coat=.4)
    stem = mat('KS_Stem', 0xf2e8c8, 0, .4, coat=.3)
    arm = node('arm', rt, (0, 0, 1.2))
    sculpt('forearm', [E((0, 0, -.12), 1, (.04, .04, .13))], arm, mat('KS_Sleeve', 0xd8b8e8, 0, .8, ntex='fabric_gray_nrm.jpg'), .004, uv=.1)
    sculpt('fist', [E((0, 0, -.27), 1, (.045, .04, .05)), E((-.035, -.01, -.25), 1, (.015, .02, .03))], arm, mat('KS_Skin', 0xf2c8a8, 0, .45, coat=.2), .003, uv=.05)
    torus('bracelet', .045, .006, (0, 0, -.22), M_gold(), arm, 24, 6)
    # the leaf: a long ruffled strip bending from the fist, hinged segments
    leaf = node('leaf', arm, (0, 0, -.3))
    segs = []
    parent = leaf
    for k in range(8):
        s = node(f'seg{k}', parent, (0, 0, -.06 if k else 0))
        w = .045 + .035 * (k / 7) ** .7
        verts = []
        for u in range(7):
            x = -w + 2 * w * u / 6
            y = .01 * math.sin(u * 2.4 + k) + (.012 if k < 3 and u == 3 else 0)
            for zz in (0, -.062):
                verts.append((x, y + .006 * math.sin(zz * 80 + u), zz))
        faces = [(2 * u, 2 * u + 2, 2 * u + 3, 2 * u + 1) for u in range(6)]
        m = mesh_obj(f'leaf_m{k}', verts, faces, red, s, smooth=True); solidify(m, .004, 0); uv_box(m, .1)
        if k < 4: stick(f'rib{k}', (0, .008, 0), (0, .008, -.062), .008 - k * .0012, stem, s, 6)
        segs.append(s); parent = s
    for k in range(10):
        drip = node(f'drip{k}', rt, (0, 0, 0)); drip.scale = (.001,) * 3
        sphere(f'drip_m{k}', .006, (0, 0, 0), mat('KS_Juice', 0xc81a1a, 0, .05, coat=1, transm=.3), drip, 8, 6)
        segs.append(drip)
    D = 1.6
    clip(arm, 'slap', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 1.5, 0)), (.7, (0, -1.3, 0)), (.85, (0, -1.4, 0)), (D, (0, -.3, 0))])
    for k in range(8):
        s = segs[k]
        clip(s, 'slap', 'rotation_euler', [(0, (0, .05 * k, 0)), (.4, (0, -.18, 0)), (.55, (0, -.05, 0)), (.7, (0, .25, 0)), (.85, (0, .3, 0)), (1.1, (0, -.1, 0)), (D, (0, .05, 0))])
    rnd = random.Random(2)
    for k in range(10):
        d = segs[8 + k]
        p0 = Vector((-.5 + rnd.uniform(-.05, .05), rnd.uniform(-.05, .05), .65)); v = Vector((-1.5 + rnd.uniform(-.5, .5), rnd.uniform(-.6, .6), rnd.uniform(.2, 1.2)))
        keys = [(0, tuple(p0)), (.7, tuple(p0))]
        for s in range(1, 8): keys.append((.7 + s * .1, tuple(p0 + v * s * .1 + Vector((0, 0, -4.9 * (s * .1) ** 2)))))
        clip(d, 'slap', 'location', keys)
        clip(d, 'slap', 'scale', [(0, (.001,) * 3), (.69, (.001,) * 3), (.72, (1, 1, 1)), (D, (1, 1, 1))])
    rest(.85)

# ================================================================ 10. cash envelope
def money_envelope(rt):
    bill = mat('ME_Bill', 0xffffff, 0, .7, tex=_tex('hd_kuro_bill.jpg', (900, 420), _bill))
    env = mat('ME_Envelope', 0xf6f2e6, 0, .7, ntex='fabric_gray_nrm.jpg', nstr=.15)
    rbox('table', (.8, .5, .03), (0, 0, .015), M_walnut(), rt, .006)
    rbox('envelope', (.24, .13, .03), (0, 0, .045), env, rt, .006)
    fl = node('flap', rt, (0, .065, .06))
    loft_v = [(-.12, 0, 0), (.12, 0, 0), (.0, -.07, 0)]
    f = mesh_obj('flap_m', loft_v, [(0, 1, 2)], env, fl); solidify(f, .0015)
    cjk('env_txt', '봉투', .02, (-.07, -.05, .0605), mat('ME_Ink', 0x1a1a1a, 0, .6), rt, .0002, (0, 0, 0))
    fans = []
    for k in range(7):
        b = node(f'fan{k}', rt, (.0, .02, .05))
        card(f'fan_bill{k}', .15, .07, (.06, 0, 0), bill, b, (0, 0, 0), .0006)
        fans.append(b)
    for k in range(3):
        x = .27 + (k % 2) * .03
        bx = node(f'brick{k}', rt, (x, -.05 + k * .08, .03 + .0), (0, 0, .2 * k))
        card(f'brick_m{k}', .15, .07, (0, 0, .015), bill, bx, (0, 0, 0), .03)
        rbox(f'band{k}', (.03, .072, .031), (0, 0, .015), mat('ME_Band', 0xc8282a, 0, .6), bx, .001)
    rbox('cheque', (.18, .08, .001), (-.27, -.1, .031), mat('ME_Cheque', 0xd8f0e0, 0, .7), rt, .0004, 1, (0, 0, .2))
    text_mesh('cheque_txt', '1,000,000,000 KURO', .009, (-.27, -.1, .032), M_blackmatte(), rt, .0002, (0, 0, .2))
    D = 1.5
    clip(fl, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.2, (0, 0, 0)), (.6, (-2.4, 0, 0)), (D, (-2.4, 0, 0))])
    for k, b in enumerate(fans):
        a = -.6 + k * .2
        clip(b, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (1.2, (0, -.05, a)), (D, (0, -.05, a))])
        clip(b, 'open', 'location', [(0, (0, .02, .05)), (.6, (0, .02, .05)), (1.2, (0, .02, .062 + k * .0012)), (D, (0, .02, .062 + k * .0012))])
    rest(1.5)

# ================================================================ 11. DNA result
def dna_result(rt):
    doc = mat('DN_Doc', 0xffffff, 0, .8, tex=_tex('hd_dna_result.jpg', (1240, 1754), _dna))
    rbox('table', (.8, .6, .03), (0, 0, .015), mat('DN_Table', 0xf2ece0, 0, .3, coat=.6), rt, .006)
    env = mat('DN_Env', 0xd8c8a0, 0, .8)
    rbox('envelope', (.25, .33, .004), (-.2, .08, .033), env, rt, .002, 1, (0, 0, .15))
    text_mesh('env_label', 'CONFIDENTIAL', .015, (-.2, .08, .036), mat('DN_Red', 0xc81a1a, 0, .5), rt, .0003, (0, 0, .15))
    # document unfolds: bottom third swings open
    top = node('doc_top', rt, (.08, -.02, .032), (0, 0, -.08))
    card('doc_upper', .21, .198, (0, .099 - .0, .0), doc, top, (0, 0, 0))
    # map UV of upper part to top 2/3 of the image
    for poly in top.children[0].data.polygons:
        for li in poly.loop_indices:
            uv = top.children[0].data.uv_layers[0].data[li].uv; uv.y = 1 / 3 + uv.y * 2 / 3
    fold = node('doc_fold', top, (0, 0, .0005))
    low = card('doc_lower', .21, .099, (0, -.0495, 0), doc, fold, (0, 0, 0))
    for poly in low.data.polygons:
        for li in poly.loop_indices:
            uv = low.data.uv_layers[0].data[li].uv; uv.y = uv.y / 3
    for k in range(2):
        lathe(f'glasses_lens{k}', [(0, 0), (.025, 0), (.025, .004), (0, .004)], (.3 + k * .06, .15, .032), mat('DN_Lens', 0xffffff, 0, .02, transm=1), rt, 24)
        torus(f'glasses_rim{k}', .026, .002, (.3 + k * .06, .15, .034), M_blackgloss(), rt, 24, 4)
    stick('glasses_arm', (.355, .15, .034), (.33, .27, .034), .0015, M_blackgloss(), rt, 4)
    lathe('tissue_box', [(0, 0), (.06, 0), (.06, .09), (0, .09)], (-.3, -.18, .03), mat('DN_Tissue', 0xf2c8d8, 0, .6), rt, 4)
    sculpt('tissue', [E((-.3, -.18, .13), 1, (.03, .015, .03))], rt, mat('DN_TissueW', 0xffffff, 0, .9), .003, uv=.05)
    D = 1.5
    clip(fold, 'reveal', 'rotation_euler', [(0, (math.pi * .98, 0, 0)), (.3, (math.pi * .98, 0, 0)), (1.0, (0, 0, 0)), (D, (0, 0, 0))])
    rest(1.5)

# ================================================================ 12. pregnancy test
def pregnancy_test(rt):
    rbox('counter', (.5, .35, .03), (0, 0, .015), mat('PT_Marble', 0xf2f0ec, 0, .15, coat=.8, ntex='stone_gray_nrm.jpg', nstr=.3), rt, .006)
    tst = node('test', rt, (0, 0, .03), (0, 0, .3))
    body = mat('PT_Body', 0xffffff, 0, .25, coat=.6)
    rbox('stick_body', (.13, .025, .012), (0, 0, .006), body, tst, .005)
    rbox('grip', (.06, .025, .0125), (-.035, 0, .006), mat('PT_Grip', 0x5ac8e8, 0, .3, coat=.6), tst, .005)
    rbox('wick', (.025, .018, .006), (.075, 0, .006), mat('PT_Wick', 0xf6f6ff, 0, .9), tst, .003)
    rbox('window', (.03, .012, .002), (.02, 0, .012), mat('PT_Window', 0xf2f2f2, 0, .3, coat=.6), tst, .001)
    rbox('control_line', (.002, .01, .001), (.012, 0, .0132), mat('PT_Line', 0xd82a5a, 0, .5), tst, .0003)
    ln = node('result_line', tst, (.026, 0, .0132)); ln.scale = (1, 1, .001)
    rbox('result_line_m', (.002, .01, .001), (0, 0, 0), mat('PT_Line', 0xd82a5a, 0, .5), ln, .0003)
    text_mesh('mark_c', 'C', .004, (.012, -.009, .0125), mat('PT_Print', 0x8a8a8a, 0, .5), tst, .0001, (0, 0, 0))
    text_mesh('mark_t', 'T', .004, (.026, -.009, .0125), mat('PT_Print', 0x8a8a8a, 0, .5), tst, .0001, (0, 0, 0))
    cap = node('cap', rt, (.12, .08, .03), (0, 0, -.4))
    rbox('cap_m', (.035, .03, .016), (0, 0, .008), mat('PT_Grip', 0x5ac8e8, 0, .3, coat=.6), cap, .006)
    rbox('box', (.16, .05, .1), (-.12, .1, .08), mat('PT_Box', 0xf6f2f6, 0, .5), rt, .004)
    text_mesh('box_brand', 'KURO TEST', .014, (-.12, .074, .1), mat('PT_Purple', 0x8a3ac8, 0, .5), rt, .0003)
    D = 3.0
    clip(ln, 'reveal', 'scale', [(0, (1, 1, .001)), (1.0, (1, 1, .001)), (2.5, (1, 1, 1)), (D, (1, 1, 1))])
    rest(3.0)

for _k in ('funeral_altar', 'press_conference', 'money_counter', 'handcuffs', 'news_desk', 'photo_line', 'shattering_vase', 'water_throw',
           'kimchi_slap', 'money_envelope', 'dna_result', 'pregnancy_test'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {'ka_funeral_altar': funeral_altar, 'ka_press_conference': press_conference, 'ka_money_counter': money_counter, 'ka_handcuffs': handcuffs,
          'ka_news_desk': news_desk, 'ka_photo_line': photo_line, 'ka_shattering_vase': shattering_vase, 'ka_water_throw': water_throw,
          'ka_kimchi_slap': kimchi_slap, 'ka_money_envelope': money_envelope, 'ka_dna_result': dna_result, 'ka_pregnancy_test': pregnancy_test}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
