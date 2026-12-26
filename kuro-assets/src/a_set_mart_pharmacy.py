"""Walk-in sets: neighbourhood supermarket and pharmacy.
ka_set_mart: KURO MART (about 14 x 10 m): four double-sided gondola aisles stocked with boxes, snack bags, bottles, cans and cup
  noodles (each product with a label band), shelf price strips, hanging aisle signs, a back wall of glass-door fridges lit
  from inside, a produce corner with crates of fruit and vegetables, two checkouts with conveyor, scanner, register screen
  and card reader, sliding entrance doors, shopping baskets, sale posters and ceiling light panels.
  Clips: 'illuminate' (lights come on), 'beep' (scanner glow blinks, register screens change), 'doors' (entrance slides open).
ka_set_pharmacy: KURO 약국 (about 7 x 5 m): a counter with a register and pill trays, a glass display case, a back wall of
  medicine shelves, a small vitamin-drink fridge, a consultation corner, a waiting bench, a green cross sign over the glass front.
  Clips: 'illuminate', 'sign' (green cross blinks).
All names fictional (KURO).  run: python3 a_set_mart_pharmacy.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, window_wall, plant

PI = math.pi
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OFF = (.001, .001, .001)
def glow(name, col, s=8): return mat(name, col, 0, .2, emit=col, emit_s=s)
def sign_tex(text, bg, fg, size=(900, 200), fs=100, font=FK):
    return lambda im, d: (d.rectangle([0, 0, size[0], size[1]], fill=bg), d.text((size[0] / 2, size[1] / 2), text, font=ImageFont.truetype(font, fs), fill=fg, anchor='mm'))
def sign(name, text, w, h, loc, bg, fg, parent, rot=(0, 0, 0), fs=None, emit=1.0, res=(900, 200)):
    import hashlib
    hk = hashlib.md5(repr((text, bg, fg, res, fs)).encode()).hexdigest()[:8]
    t = _tex(f'mp_{name}_{hk}.jpg', res, sign_tex(text, bg, fg, res, fs or int(res[1] * .55)))
    return plane_uv(name, w, h, loc, mat('MP_' + name + '_' + hk, 0xffffff, 0, .4, tex=t, emit_tex=emit > 0, emit=0xffffff, emit_s=emit), parent, rot=rot)

PAL = [0xd8342c, 0xf0a020, 0x2a7ad0, 0x2aa858, 0xf4d23a, 0x8a4ad0, 0xe8e2d4, 0x20242c, 0xe8608a, 0x30b8c0, 0xb06a30, 0xf07a2a, 0x6a8a2a, 0xc8c8cc]
def prod_mats():
    return [mat(f'MP_P{c:06x}', c, 0, .45, coat=.3) for c in PAL] + [mat('MP_Label', 0xf4f2ec, 0, .5), mat('MP_Cap', 0xe8e8e8, 0, .3)]

def stock(mb, rnd, x0, x1, y, z, depth, kind, face):
    """fill one shelf run from x0..x1 (local, along x) at height z; face = +1 products face -y side"""
    x = x0 + .01; NL = len(PAL)
    while x < x1 - .05:
        k = kind if kind != 'mix' else rnd.choice(('box', 'bag', 'bottle', 'can', 'cup'))
        ci = rnd.randrange(NL); n = rnd.randint(2, 5)
        if k == 'box':
            w, d, h = rnd.uniform(.2, .3), rnd.uniform(.07, .1), rnd.uniform(.18, .28)
        elif k == 'bag':
            w, d, h = rnd.uniform(.22, .3), rnd.uniform(.08, .12), rnd.uniform(.24, .32)
        elif k == 'bottle':
            w = d = rnd.uniform(.06, .085); h = rnd.uniform(.22, .32)
        elif k == 'can':
            w = d = .066; h = .12
        else:
            w = d = .1; h = .1
        if x + w > x1: break
        for j in range(min(2, max(1, int(depth / (d + .01))))):
            yy = y - face * (depth / 2 - (j + .5) * (d + .01))
            cx = x + w / 2
            if k in ('box', 'bag'):
                mb.box((w, d, h), (cx, yy, z + h / 2), ci)
                if j == 0:
                    mb.box((w * .75, .004, h * .32), (cx, yy - face * (d / 2 + .002), z + h * .55), NL)
                    mb.box((w * .3, .005, h * .14), (cx - w * .18, yy - face * (d / 2 + .003), z + h * .8), (ci + 3) % NL)
            elif k == 'bottle':
                mb.cyl(w / 2, h * .72, (cx, yy, z), ci, 8)
                mb.cyl(w / 2, h * .18, (cx, yy, z + h * .72), ci, 8, r2=w * .18)
                mb.cyl(w * .2, h * .1, (cx, yy, z + h * .9), NL + 1, 6)
                if j == 0: mb.cyl(w / 2 + .002, h * .25, (cx, yy, z + h * .3), NL, 8)
            elif k == 'can':
                mb.cyl(w / 2, h * 2, (cx, yy, z), ci, 8)
            else:
                mb.cyl(w / 2, h, (cx, yy, z), ci, 10, r2=w * .42)
                mb.cyl(w / 2 + .003, .012, (cx, yy, z + h), NL, 10)
        x += w + .012

def gondola(name, parent, loc, L, tiers, rnd, kinds, H=1.8, Dp=.9):
    g = node(name, parent, loc)
    fm = mat('MP_Shelf', 0xe8eaec, .2, .45)
    mb = MB()
    mb.box((.04, L, H), (0, 0, H / 2), 0)                              # centre back panel
    mb.box((Dp, L, .12), (0, 0, .06), 0)                               # kick plate
    for s in (-1, 1):
        mb.box((Dp, .04, H), (0, s * L / 2, H / 2), 0)                 # end uprights
    zs = [.12 + i * (H - .2) / tiers for i in range(tiers)]
    for z in zs:
        for s in (-1, 1):
            mb.box((Dp / 2 - .03, L - .06, .025), (s * Dp / 4, 0, z), 0)
            mb.box((.004, L - .06, .035), (s * (Dp / 2 - .02), 0, z + .005), 1)   # price strip
    sh = mb.done(f'{name}_frame', [fm, mat('MP_PriceStrip', 0xffe24a, 0, .5)], g)
    pm = MB()
    for side in (-1, 1):
        for i, z in enumerate(zs):
            kind = kinds[(i + (side > 0)) % len(kinds)]
            # local x along the gondola: build in a rotated frame (aisle runs along y)
            sub = MB(); stock(sub, rnd, -L / 2 + .04, L / 2 - .04, 0, z + .015, Dp / 2 - .08, kind, 1)
            import bmesh as _bm
            M = Matrix.Translation((side * (Dp / 4 + .01), 0, 0)) @ Matrix.Rotation(-side * PI / 2, 4, 'Z')
            _bm.ops.transform(sub.bm, matrix=M, verts=sub.bm.verts)
            me = bpy.data.meshes.new('tmp'); sub.bm.to_mesh(me); sub.bm.free()
            pm.bm.from_mesh(me); bpy.data.meshes.remove(me)
    pr = pm.done(f'{name}_stock', prod_mats(), g, uv=.2)
    # price tags (small white cards)
    return g

def mart(rt):
    rnd = random.Random(11)
    X0, X1, Y0, Y1, H = -7, 7, -5, 5, 3.6
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('MP_Floor', 0xe8e6e0, 0, .15, tex='tile_white_col.jpg', coat=.8), rt), 1.0)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('MP_Ceil', 0xf0f0ec, 0, .9), rt)
    wm = mat('MP_Wall', 0xf2f2ee, 0, .7)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm, t=.15)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.15)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.15)
    box('w_front_low', (X1 - X0, .12, .3), (0, Y0, .15), wm, rt)
    window_wall(rt, X0 + .06, 2.9, Y0, .32, H - .5, 5, 'win')
    box('front_header', (X1 - X0, .14, .5), (0, Y0, H - .25), mat('MP_Brand', 0xd0242c, 0, .4), rt)
    sign('logo_in', 'KURO MART', 3.0, .4, (-3.5, Y0 + .08, H - .25), (208, 36, 44), (255, 255, 255), rt, rot=(0, 0, PI), res=(900, 120))
    plane_uv('outside', 18, 5, (0, Y0 - 5, 2), mat('MP_Out', 0xffffff, 0, 1, tex='concrete_col.jpg', emit_tex=True, emit=0xffffff, emit_s=.8), rt, rot=(0, 0, PI))
    # entrance sliding doors at x 3..6
    gm = mat('MP_DoorGlass', 0xe0ecf0, 0, .03, transm=.9, alpha=.25); fr = mat('MP_DoorFrame', 0x9aa0a6, .8, .3)
    box('door_head', (3.2, .16, .3), (4.5, Y0, H - .65), fr, rt)
    doors = []
    for k, s in enumerate((-1, 1)):
        d = node(f'door{k}', rt, (4.5 + s * .75, Y0, 0)); doors.append((d, s))
        box(f'door{k}_glass', (1.48, .03, 2.4), (0, 0, 1.25), gm, d); box(f'door{k}_rail', (1.5, .05, .06), (0, 0, 2.47), fr, d)
        box(f'door{k}_sideL', (.05, .05, 2.4), (-.72, 0, 1.25), fr, d); box(f'door{k}_sideR', (.05, .05, 2.4), (.72, 0, 1.25), fr, d)
    # aisles
    kinds_sets = [('bag', 'bag', 'box'), ('cup', 'box', 'cup'), ('bottle', 'can', 'bottle'), ('box', 'mix', 'bottle')]
    names = ['과자', '라면', '음료', '생활용품']
    for i, x in enumerate((-4.6, -1.8, 1.0, 3.8)):
        gondola(f'aisle{i}', rt, (x, 1.0, 0), 5.6, 5, rnd, kinds_sets[i])
        hg = node(f'aisle_sign{i}', rt, (x, -1.6, 2.75))
        stick(f'aisle_sign{i}_w1', (-.4, 0, .25), (-.4, 0, .85), .006, M_chrome(), hg, 6); stick(f'aisle_sign{i}_w2', (.4, 0, .25), (.4, 0, .85), .006, M_chrome(), hg, 6)
        box(f'aisle_sign{i}_board', (1.1, .04, .5), (0, 0, 0), mat('MP_SignBoard', 0xd0242c, 0, .4), hg)
        for s in (-1, 1):
            sign(f'aisle{i}_txt{s}', f'{i + 1}  {names[i]}', 1.0, .42, (0, s * .025, 0), (208, 36, 44), (255, 255, 255), hg, rot=(0, 0, 0 if s < 0 else PI), res=(600, 250))
    # back fridge wall
    fz = node('fridges', rt, (0, Y1 - .45, 0))
    fb = mat('MP_FridgeBody', 0x2a2e34, .3, .4)
    box('fridge_body', (12.6, .8, 2.3), (0, 0, 1.15), fb, fz)
    box('fridge_inner', (12.4, .02, 2.0), (0, .3, 1.15), glow('MP_FridgeLight', 0xf4f8ff, 2.5), fz)
    pm = MB()
    for k in range(14):
        x0 = -6.2 + k * .9
        for t in range(5):
            stock(pm, rnd, x0, x0 + .85, .05, .25 + t * .4, .5, rnd.choice(('bottle', 'can', 'bottle', 'box')), 1)
    pm.done('fridge_stock', prod_mats(), fz, uv=.2)
    for k in range(14):
        x0 = -6.2 + k * .9 + .425
        box(f'fridge_door{k}', (.86, .03, 2.0), (x0, -.42, 1.15), gm, fz)
        box(f'fridge_doorframe{k}', (.04, .05, 2.0), (x0 - .43, -.42, 1.15), fb, fz)
        box(f'fridge_handle{k}', (.02, .04, .6), (x0 + .34, -.46, 1.2), M_chrome(), fz)
    sign('fridge_sign', '냉장 · 음료', 3.0, .4, (0, -.41, 2.5), (40, 110, 200), (255, 255, 255), fz, res=(900, 120))
    # produce corner (left wall)
    pc = node('produce', rt, (X0 + .7, 1.0, 0))
    cr = mat('MP_Crate', 0x9a6a3a, 0, .7, tex='wood_pine_col.jpg')
    fruit = [(0xd02a20, .045), (0xf08a20, .045), (0xe8d030, .04), (0x5aa030, .05), (0x6a2a6a, .02), (0xe0e0c8, .06)]
    fm = MB()
    for j in range(6):
        y = -2.2 + j * .9
        g = node(f'crate{j}', pc, (0, y, .55), (0, -.35, 0))
        box(f'crate{j}_box', (.8, .8, .18), (0, 0, 0), cr, g)
        col, r = fruit[j]
        sub = MB()
        for a in range(int(.7 / (2 * r))):
            for b in range(int(.7 / (2 * r))):
                sub.bm and None
                bmesh.ops.create_uvsphere(sub.bm, u_segments=8, v_segments=6, radius=r,
                                          matrix=Matrix.Translation((-.35 + r + a * 2 * r + rnd.uniform(-.004, .004), -.35 + r + b * 2 * r, .09 + r * .7)))
        sub.done(f'crate{j}_fruit', [mat(f'MP_Fruit{col:06x}', col, 0, .35, coat=.4)], g, uv=0)
        box(f'crate{j}_stand', (.7, .7, .55), (0, y, .27), cr, pc)
        sign(f'price{j}', ['사과 3,900', '귤 4,500', '바나나 2,980', '배추 3,200', '포도 6,900', '양파 1,990'][j], .4, .14, (.42, y, .75), (255, 236, 60), (200, 20, 20), pc, rot=(0, 0, PI / 2), emit=0, res=(400, 140))
    # checkouts
    ck = node('checkouts', rt)
    scanners, screens = [], []
    for k, x in enumerate((-3.5, -.5)):
        g = node(f'checkout{k}', ck, (x, -3.6, 0))
        rbox(f'co{k}_body', (2.2, .6, .9), (0, 0, .45), mat('MP_Counter', 0xf0f0ee, 0, .4), g, .01)
        box(f'co{k}_belt', (1.4, .44, .02), (-.35, 0, .91), mat('MP_Belt', 0x18181a, 0, .7), g)
        box(f'co{k}_scan', (.4, .4, .03), (.6, 0, .915), M_blackgloss(), g)
        sc = box(f'co{k}_scanglow', (.25, .2, .005), (.6, 0, .932), glow('MP_ScanRed', 0xff2020, 10), g); scanners.append(sc)
        rbox(f'co{k}_reg', (.36, .3, .14), (.85, .45, .98), M_blackmatte(), g, .01)
        mon = node(f'co{k}_mon', g, (.85, .45, 1.05), (0, 0, PI))
        stick(f'co{k}_monpost', (0, 0, 0), (0, 0, .22), .02, M_satin(), mon, 8)
        rbox(f'co{k}_monframe', (.4, .04, .28), (0, 0, .36), M_blackgloss(), mon, .008)
        a = sign(f'co{k}_scr_a', '₩12,400', .36, .24, (0, -.022, .36), (10, 30, 60), (120, 230, 255), mon, rot=(0, 0, 0), res=(360, 240), fs=70)
        b = sign(f'co{k}_scr_b', '감사합니다', .36, .24, (0, -.023, .36), (10, 60, 30), (180, 255, 180), mon, rot=(0, 0, 0), res=(360, 240), fs=60)
        b.scale = OFF; screens.append((a, b))
        box(f'co{k}_cardreader', (.09, .14, .05), (.55, -.34, .95), M_blackmatte(), g, rot=(.4, 0, 0))
        box(f'co{k}_bagstand', (.6, .4, .02), (1.35, 0, .78), M_satin(), g)
        box(f'co{k}_lane', (.04, .04, 1.1), (1.1, -.5, .55), M_chrome(), g)
        sign(f'co{k}_num', f'{k + 1}', .25, .25, (0, 0, 2.2), (208, 36, 44), (255, 255, 255), g, res=(200, 200))
    # baskets stack near the door
    bm_ = mat('MP_Basket', 0xd8242c, 0, .5)
    for k in range(6):
        rbox(f'basket{k}', (.45, .32, .22), (5.6, -3.8, .12 + k * .05), bm_, rt, .02)
    # sale posters
    for k, (txt, x) in enumerate((('1+1 행사', -6.95), ('오늘의 특가', -6.95))):
        sign(f'poster{k}', txt, 1.0, .7, (x + .01, -3.5 + k * 1.3, 1.9), (255, 220, 40), (210, 20, 30), rt, rot=(0, 0, PI / 2), emit=.3, res=(500, 350))
    lights = node('lights', rt)
    for i in range(5):
        for j in range(4): box(f'panel{i}{j}', (1.2, .6, .04), (-5.6 + i * 2.8, -3.2 + j * 2.4, H - .03), glow('MP_Panel', 0xf8faff, 7), lights)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, s in enumerate(scanners):
        clip(s, 'beep', 'scale', [(0, (1, 1, 1))] + [(t, (1, 1, 1) if q % 2 == 0 else OFF) for q, t in enumerate([.3 + .12 * i + k * .05 for i in range(12)])] + [(2.4, (1, 1, 1))])
    for a, b in screens:
        clip(a, 'beep', 'scale', [(0, (1, 1, 1)), (1.8, (1, 1, 1)), (1.81, OFF), (2.4, OFF)])
        clip(b, 'beep', 'scale', [(0, OFF), (1.8, OFF), (1.81, (1, 1, 1)), (2.4, (1, 1, 1))])
    for d, s in doors:
        x = d.location.x
        clip(d, 'doors', 'location', [(0, (x, Y0, 0)), (.3, (x, Y0, 0)), (1.2, (x + s * 1.45, Y0, 0)), (2.5, (x + s * 1.45, Y0, 0)), (3.4, (x, Y0, 0))])
    return rt

def pharmacy(rt):
    rnd = random.Random(5)
    X0, X1, Y0, Y1, H = -3.5, 3.5, -2.5, 2.5, 3.0
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('PH_Floor', 0xeeeeea, 0, .2, tex='tile_white_col.jpg', coat=.7), rt), 1.0)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('PH_Ceil', 0xf4f4f0, 0, .9), rt)
    wm = mat('PH_Wall', 0xeef4f0, 0, .7)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm, t=.15)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.15)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.15)
    box('w_front_low', (X1 - X0, .12, .3), (0, Y0, .15), wm, rt)
    window_wall(rt, X0 + .06, X1 - .06, Y0, .32, H - .45, 4, 'win')
    box('front_header', (X1 - X0, .14, .4), (0, Y0, H - .2), mat('PH_Brand', 0x18a058, 0, .4), rt)
    sign('logo_in', 'KURO 약국', 2.2, .34, (0, Y0 + .08, H - .2), (24, 160, 88), (255, 255, 255), rt, rot=(0, 0, PI), res=(900, 140))
    plane_uv('outside', 10, 4, (0, Y0 - 4, 1.8), mat('PH_Out', 0xffffff, 0, 1, tex='concrete_col.jpg', emit_tex=True, emit=0xffffff, emit_s=.8), rt, rot=(0, 0, PI))
    # back wall medicine shelves
    sh = node('med_shelves', rt, (0, Y1 - .25, 0))
    fm = mat('PH_Shelf', 0xf4f4f2, 0, .4)
    mb = MB()
    mb.box((6.6, .4, .02), (0, 0, .02), 0)
    for t in range(7): mb.box((6.6, .38, .02), (0, 0, .5 + t * .32), 0)
    for k in range(7): mb.box((.03, .4, 2.5), (-3.3 + k * 1.1, 0, 1.25), 0)
    mb.done('med_shelf_frame', [fm], sh)
    pm = MB()
    for t in range(6):
        stock(pm, rnd, -3.25, 3.25, .02, .52 + t * .32, .3, 'box', 1)
    # medicine boxes are small: shrink the stocked run
    st = pm.done('med_stock', prod_mats(), sh, uv=.2)
    st.scale = (1, 1, .62); st.location = (0, 0, .2)
    # counter + display
    c = node('counter', rt, (0, .6, 0))
    rbox('counter_body', (4.0, .6, 1.0), (0, 0, .5), mat('PH_Counter', 0xffffff, 0, .4), c, .01)
    box('counter_top', (4.1, .7, .04), (0, 0, 1.02), mat('PH_Top', 0x2a8a5a, 0, .3, coat=.5), c)
    rbox('register', (.36, .3, .14), (1.3, .05, 1.11), M_blackmatte(), c, .01)
    box('card_reader', (.09, .14, .05), (.9, -.2, 1.07), M_blackmatte(), c, rot=(.4, 0, 0))
    for k in range(4):
        box(f'pill_tray{k}', (.3, .22, .03), (-1.2 + k * .35, .1, 1.055), mat('PH_Tray', 0xf0f0f0, 0, .3), c)
    box('pill_bag_stack', (.25, .18, .12), (-.2, .15, 1.1), mat('PH_PillBag', 0xf8f8f0, 0, .5), c)
    dc = node('display', rt, (-1.6, -1.0, 0))
    rbox('disp_base', (1.6, .5, .7), (0, 0, .35), mat('PH_Counter2', 0xf4f4f2, 0, .4), dc, .01)
    box('disp_glass', (1.6, .5, .4), (0, 0, .92), mat('PH_Glass', 0xe8f4f0, 0, .03, transm=.9, alpha=.2), dc)
    dm = MB(); stock(dm, rnd, -.75, .75, 0, .72, .4, 'box', 1); o = dm.done('disp_stock', prod_mats(), dc, uv=.2); o.scale = (1, 1, .5); o.location = (0, 0, .36)
    # vitamin drink fridge
    vf = node('vit_fridge', rt, (X1 - .45, .3, 0), (0, 0, PI / 2))
    box('vf_body', (.7, .6, 1.8), (0, 0, .9), mat('PH_Fridge', 0xf0f0f0, 0, .4), vf)
    box('vf_inner', (.6, .02, 1.5), (0, .2, .95), glow('PH_FridgeLight', 0xf4f8ff, 2.5), vf)
    vm = MB()
    for t in range(4): stock(vm, rnd, -.28, .28, -.02, .3 + t * .37, .3, 'bottle', 1)
    o = vm.done('vf_stock', prod_mats(), vf, uv=.2); o.scale = (1, 1, .55); o.location = (0, 0, .13)
    box('vf_door', (.66, .03, 1.6), (0, -.31, .95), mat('PH_Glass2', 0xe8f4f0, 0, .03, transm=.9, alpha=.2), vf)
    # bench + consultation
    bench = node('bench', rt, (X0 + .45, -.8, 0), (0, 0, -PI / 2))
    rbox('bench_seat', (1.4, .42, .06), (0, 0, .45), mat('PH_Bench', 0x6a8aa0, 0, .5), bench, .02)
    for s in (-1, 1): box(f'bench_leg{s}', (.05, .4, .42), (s * .6, 0, .22), M_satin(), bench)
    plant('plant', rt, (X0 + .4, 1.8, 0), 1.2)
    sign('notice', '복약 상담 · 처방전 접수', 1.4, .3, (X0 + .08, .6, 1.9), (240, 250, 244), (24, 120, 70), rt, rot=(0, 0, PI / 2), emit=.2, res=(800, 170))
    # green cross sign outside, above the glass front
    cross = node('cross', rt, (2.6, Y0 - .35, H - .55))
    stick('cross_arm', (0, .35, 0), (0, 0, 0), .02, M_satin(), cross, 8)
    cg = glow('PH_Cross', 0x20d070, 9)
    box('cross_v', (.12, .08, .5), (0, 0, 0), cg, cross); box('cross_h', (.5, .08, .12), (0, 0, 0), cg, cross)
    lights = node('lights', rt)
    for i in range(3):
        for j in range(2): box(f'panel{i}{j}', (1.2, .6, .04), (-2.2 + i * 2.2, -1.0 + j * 2.0, H - .03), glow('PH_Panel', 0xf8faff, 6), lights)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    keys = [(0, (1, 1, 1))]
    for q in range(8): keys += [(.25 + q * .5, OFF), (.5 + q * .5, (1, 1, 1))]
    s2 = node('cross_glow', cross)
    for o in (bpy.data.objects['cross_v'], bpy.data.objects['cross_h']): o.parent = s2
    clip(s2, 'sign', 'scale', keys)
    return rt

from mathutils import Matrix
import bmesh
for f in (mart, pharmacy): f.keep_origin = True
ASSETS = {'ka_set_mart': mart, 'ka_set_pharmacy': pharmacy}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
