"""Walk-in sets: traditional market arcade and funeral hall.
ka_set_market: covered traditional market lane (about 30 x 6 m): a translucent arched roof on steel trusses, stalls on both
  sides with awnings, hanging bulbs and price cards: fruit, vegetables, fish on ice, rice cakes, side dishes, spices in sacks,
  a tteokbokki cart with steam, plastic crates, a hand cart, hanging signs and fictional shop names.  Clips: 'illuminate'
  (bulbs on), 'sway' (bulbs and signs swing), 'steam'.
ka_set_funeral: funeral hall reception room (about 10 x 8 m): a white-chrysanthemum altar with a portrait frame, candles and
  incense, a condolence table with guest book and envelopes box, wreath stands, and a dining room with low tables, cushions,
  and dishes (yukgaejang, rice cake, fruit), shoe shelf at the step, lattice screens.  Clips: 'flicker' (candles), 'smoke'
  (incense smoke rises), 'illuminate'.
All names fictional (KURO).  run: python3 a_set_market_funeral.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd2 import sculpt, E
from a_props_hd5 import puffs
from a_set_aptunit import wall, plant

PI = math.pi
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OFF = (.001, .001, .001)

def glow(name, col, s=8): return mat(name, col, 0, .2, emit=col, emit_s=s)
def sign_tex(text, bg, fg, size=(900, 200), fs=100, font=FK):
    return lambda im, d: (d.rectangle([0, 0, size[0], size[1]], fill=bg), d.text((size[0] / 2, size[1] / 2), text, font=ImageFont.truetype(font, fs), fill=fg, anchor='mm'))
def M_pole(): return mat('MF_Pole', 0x4a4e52, .6, .4)

# ================================================================ market
def heap(name, parent, cx, cy, z, w, d, n, r, col_list, rad, res=.008, squash=1.0):
    g = node(name, parent)
    for k in range(n):
        x = cx + r.uniform(-w / 2, w / 2); y = cy + r.uniform(-d / 2, d / 2)
        h = z + rad * (1 + .8 * (1 - (abs(x - cx) / (w / 2 + 1e-6)) ** 2) * (1 - (abs(y - cy) / (d / 2 + 1e-6)) ** 2)) * r.uniform(.6, 1.4)
        col = r.choice(col_list)
        sphere(f'{name}_{k}', rad, (x, y, h), mat(f'MF_Item{col:06x}', col, 0, .35, coat=.3), g, 10, 6, (1, 1, squash))
    return g

def stall(name, parent, x, side, kind, r, bulbs, signs):
    y0 = side * 2.0
    g = node(name, parent, (x, y0, 0))
    rz = 0 if side < 0 else PI
    g.rotation_euler = (0, 0, rz)
    # local: stall faces +y (toward the lane) when side<0
    rbox(f'{name}_table', (2.6, 1.1, .08), (0, 0, .78), mat('MF_Table', 0xffffff, 0, .6, tex='wood_pine_col.jpg'), g, .01)
    for sx in (-1, 1): box(f'{name}_leg{sx}', (.08, 1.0, .76), (sx * 1.2, 0, .38), M_pole(), g)
    box(f'{name}_backwall', (2.9, .1, 2.8), (0, -1.3, 1.4), mat('MF_ShopWall', 0xd8d0c0, 0, .8, tex='concrete_col.jpg'), g)
    shutter = mat('MF_Shutter', 0x9a9ea2, .6, .45)
    box(f'{name}_shutter_box', (2.9, .3, .3), (0, -1.15, 2.95), shutter, g)
    awn_col = r.choice((0xd82a2a, 0x2a6ad8, 0x2a9a4a, 0xe8a020))
    rbox(f'{name}_awning', (2.9, 1.4, .03), (0, -.35, 2.5), mat(f'MF_Awn{awn_col:06x}', awn_col, 0, .6, double=True), g, .005, rot=(-.28, 0, 0))
    for k in range(6): box(f'{name}_awn_stripe{k}', (.2, 1.41, .032), (-1.25 + k * .5, -.35, 2.5), mat('MF_AwnW', 0xf4f4f0, 0, .6), g, rot=(-.28, 0, 0))
    shop = {'fruit': 'KURO 과일', 'veg': 'KURO 야채', 'fish': 'KURO 수산', 'ricecake': 'KURO 떡집', 'banchan': 'KURO 반찬', 'spice': 'KURO 건어물'}[kind]
    sg = node(f'{name}_sign', g, (0, -1.0, 3.25))
    plane_uv(f'{name}_sign_m', 2.2, .45, (0, 0, 0), mat(f'MF_Sign{kind}', 0xffffff, 0, .5, tex=_tex(f'mf_sign_{kind}.jpg', (880, 180), sign_tex(shop, (250, 246, 236), (180, 30, 30), (880, 180), 110))), sg, rot=(0, 0, PI))
    signs.append(sg)
    if kind == 'fruit':
        for k in range(4): rbox(f'{name}_box{k}', (.55, .45, .12), (-.9 + k * .6, .1, .88), mat('MF_Box', 0xd8b080, 0, .8), g, .01)
        for k, cols in enumerate(((0xd82a2a, 0xc81a1a), (0xf0a020, 0xe88a10), (0xe8d040, 0xf0e060), (0x6a2a6a, 0x4a1a4a))):
            heap(f'{name}_fruit{k}', g, -.9 + k * .6, .1, .94, .45, .35, 14, r, cols, .045)
    elif kind == 'veg':
        for k in range(3):
            lathe(f'{name}_basket{k}', [(0, 0), (.25, 0), (.3, .15), (0, .02)], (-.8 + k * .8, .1, .82), mat('MF_Basket', 0xb88a4a, 0, .7), g, 20, close_top=False)
        heap(f'{name}_cabbage', g, -.8, .1, .9, .3, .3, 5, r, (0xb8d880, 0xa8c870), .1)
        heap(f'{name}_onion', g, 0, .1, .9, .3, .3, 12, r, (0xd8a060, 0xc89050), .05)
        for k in range(8): sculpt(f'{name}_radish{k}', [E((.6 + k * .04, .0 + (k % 2) * .1, .9), 1, (.03, .2, .03))], g, mat('MF_Radish', 0xf2f0ea, 0, .4), res=.008)
    elif kind == 'fish':
        box(f'{name}_ice', (2.4, .9, .1), (0, 0, .87), mat('MF_Ice', 0xe8f4ff, 0, .15, transm=.4, ntex='concrete_nrm.jpg', nstr=.6), g)
        for k in range(8):
            fx = -1.0 + k * .28
            sculpt(f'{name}_fish{k}', [E((fx, 0, .95), 1, (.05, .22, .035)), E((fx, .24, .95), 1, (.03, .05, .02))], g, mat('MF_Fish', 0x8a9ab0, .4, .25, coat=.6), res=.006)
    elif kind == 'ricecake':
        for k in range(5):
            col = [0xf4f0e8, 0xe8a0b0, 0x8ac08a, 0xe8d080, 0x6a4a3a][k]
            for j in range(6): rbox(f'{name}_tteok{k}{j}', (.12, .08, .04), (-1.0 + k * .45 + (j % 2) * .14, -.1 + (j // 2) * .12, .85), mat(f'MF_Tteok{k}', col, 0, .5), g, .015)
    elif kind == 'banchan':
        for k in range(8):
            col = [0xc84a2a, 0x4a8a3a, 0xe8d070, 0x8a5a2a][k % 4]
            box(f'{name}_tray{k}', (.28, .22, .06), (-1.0 + (k % 4) * .6, -.15 + (k // 4) * .3, .85), M_satin(), g)
            sculpt(f'{name}_side{k}', [E((-1.0 + (k % 4) * .6, -.15 + (k // 4) * .3, .89), 1, (.12, .09, .025))], g, mat(f'MF_Side{k % 4}', col, 0, .5), res=.008)
    elif kind == 'spice':
        for k in range(4):
            sx = -.9 + k * .6
            lathe(f'{name}_sack{k}', [(0, 0), (.22, 0), (.25, .35), (.22, .42), (0, .4)], (sx, .1, .82), mat('MF_Sack', 0xd8c8a0, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1), g, 16)
            cyl(f'{name}_spice{k}', .2, .02, (sx, .1, 1.2), mat(f'MF_Spice{k}', [0xc82a1a, 0xe8c040, 0x6a4a2a, 0xf0e8d8][k], 0, .9), g, 16)
    for k in range(3):
        plane_uv(f'{name}_price{k}', .14, .1, (-.9 + k * .9, .56, 1.02), mat('MF_Price', 0xffffff, 0, .6, tex=_tex(f'mf_price{k}.jpg', (140, 100), sign_tex(['3,000', '5,000', '1만원'][k], (255, 255, 240), (200, 30, 30), (140, 100), 32))), g, rot=(.0, 0, PI))
    for k in range(2):
        b = node(f'{name}_bulb{k}', g, (-.7 + k * 1.4, .2, 2.4))
        stick(f'{name}_bulb_wire{k}', (0, 0, 0), (0, 0, -.35), .004, M_blackmatte(), b, 4)
        sphere(f'{name}_bulb_m{k}', .06, (0, 0, -.4), glow('MF_Bulb', 0xffd090, 15), b, 12, 8, (1, 1, 1.2))
        bulbs.append(b)
    return g

def market(rt):
    L = 30.0; Wd = 6.0; H = 5.5
    uv_box(box('floor', (L, Wd + 2, .1), (0, 0, -.05), mat('MF_Floor', 0xa8a49c, 0, .5, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=.7, coat=.3), rt), 2)
    # trusses + roof
    for k in range(11):
        x = -L / 2 + k * 3
        for s in (-1, 1): stick(f'col{k}{s}', (x, s * (Wd / 2 + .9), 0), (x, s * (Wd / 2 + .9), H - .8), .08, M_pole(), rt, 10)
        pts = [(x, (Wd / 2 + .9) * math.cos(PI * i / 12), H - .8 + 1.6 * math.sin(PI * i / 12)) for i in range(13)]
        tube(f'truss{k}', pts, .06, M_pole(), rt, 8)
    import bmesh
    bm = bmesh.new(); rows = []
    for i in range(13):
        a = PI * i / 12; row = []
        for xx in (-L / 2, L / 2): row.append(bm.verts.new((xx, (Wd / 2 + .9) * math.cos(a), H - .8 + 1.6 * math.sin(a) + .05)))
        rows.append(row)
    for i in range(12): bm.faces.new((rows[i][0], rows[i][1], rows[i + 1][1], rows[i + 1][0]))
    from_bm('roof', bm, mat('MF_Roof', 0xf0f4f0, 0, .4, transm=.5, alpha=.55, double=True, emit=0xf4f8f0, emit_s=.6), rt)
    r = random.Random(13); bulbs = []; signs = []
    kinds = ['fruit', 'veg', 'fish', 'ricecake', 'banchan', 'spice']
    for k in range(9):
        x = -L / 2 + 1.7 + k * 3.2
        stall(f'stN{k}', rt, x, 1, kinds[k % 6], r, bulbs, signs)
        stall(f'stS{k}', rt, x, -1, kinds[(k + 3) % 6], r, bulbs, signs)
    # tteokbokki cart in the lane
    cart = node('tteok_cart', rt, (2.0, -.4, 0))
    rbox('cart_body', (1.8, .9, .85), (0, 0, .425), mat('MF_Cart', 0xd82a2a, .1, .4), cart, .02)
    for sx in (-1, 1): cyl(f'cart_wheel{sx}', .2, .06, (sx * .7, .48, .2), M_blackmatte(), cart, 16, rot=(PI / 2, 0, 0))
    rbox('cart_pan', (1.2, .7, .08), (-.2, 0, .9), M_satin(), cart, .02)
    for k in range(30):
        sculpt(f'tteokbokki{k}', [E((-.7 + (k % 10) * .1, -.25 + (k // 10) * .2, .96), 1, (.012, .045, .012))], cart, mat('MF_Tteokbokki', 0xd83a1a, 0, .3, coat=.6), res=.004)
    lathe('cart_pot', [(0, 0), (.2, 0), (.22, .3), (0, .3)], (.6, 0, .85), M_satin(), cart, 20, close_top=False)
    steam = node('steam', rt)
    puffs(steam, (2.6, -.4, 1.2), 5, 4.0, .9, .05, 'steam_', spread=.1)
    # crates + hand cart
    for k in range(6): rbox(f'crate{k}', (.55, .38, .3), (-11 + (k % 3) * .6, 1.2 * (1 if k < 3 else -1), .15 + (k % 2) * 0), mat(f'MF_Crate{k % 3}', [0x2a6ad8, 0x2a9a4a, 0xe8a020][k % 3], 0, .5), rt, .02)
    hc = node('hand_cart', rt, (8, .8, 0), (0, 0, .4))
    rbox('hc_bed', (.6, .9, .03), (0, 0, .2), M_pole(), hc, .01)
    tube('hc_handle', [(-.28, .45, .2), (-.28, .5, 1.1), (.28, .5, 1.1), (.28, .45, .2)], .015, M_pole(), hc, 6)
    for sx in (-1, 1): cyl(f'hc_wheel{sx}', .1, .04, (sx * .3, -.35, .1), M_blackmatte(), hc, 14, rot=(0, PI / 2, 0))
    plane_uv('gate_sign', 5, 1.0, (-L / 2 + .1, 0, H - .5), mat('MF_Gate', 0xffffff, 0, .4, tex=_tex('mf_gate.jpg', (1000, 200), sign_tex('KURO 전통시장', (30, 70, 140), (255, 255, 255), (1000, 200), 120)), emit_tex=True, emit=0xffffff, emit_s=1.2), rt, rot=(0, 0, PI / 2))
    D_ = 4.0
    for b in bulbs: clip(b, 'illuminate', 'scale', [(0, OFF), (.5, OFF), (.55, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, b in enumerate(bulbs + signs):
        clip(b, 'sway', 'rotation_euler', [(t, (.06 * math.sin(t * 2.0 + k), .04 * math.cos(t * 1.6 + k), 0)) for t in [i * .25 for i in range(17)]])

# ================================================================ funeral hall
def chrysanthemum_bank(name, parent, x0, x1, z0, z1, y, r, n):
    g = node(name, parent)
    rbox(f'{name}_base', (x1 - x0 + .1, .12, z1 - z0 + .1), ((x0 + x1) / 2, y + .08, (z0 + z1) / 2), mat('MF_Leaves', 0x3a5a2a, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=1.5), g, .05)
    mm = mat('MF_Mum', 0xf8f8f2, 0, .75, ntex='fabric_gray_nrm.jpg', nstr=2.0)
    cols = int((x1 - x0) / .085); rows_ = int((z1 - z0) / .085)
    for i in range(cols):
        for j in range(rows_):
            if r.random() < .08: continue
            x = x0 + (i + .5) * (x1 - x0) / cols + r.uniform(-.015, .015); z = z0 + (j + .5) * (z1 - z0) / rows_ + r.uniform(-.015, .015)
            sphere(f'{name}_{i}_{j}', .045, (x, y + r.uniform(-.015, .015), z), mm, g, 8, 5, (1, .6, 1))
    return g

def funeral(rt):
    X0, X1, Y0, Y1, H = -5, 5, -4, 4, 2.8
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('MF_FFloor', 0xffffff, 0, .4, tex='wood_pine_col.jpg', coat=.3), rt), 1.5)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('MF_FCeil', 0xf4f2ee, 0, .9), rt)
    wm = mat('MF_FWall', 0xe8e4dc, 0, .8)
    for nm, a, b in (('w_back', (X0, Y1), (X1, Y1)), ('w_front', (X0, Y0), (X1, Y0)), ('w_left', (X0, Y0), (X0, Y1)), ('w_right', (X1, Y0), (X1, Y1))):
        wall(nm, a, b, rt, [(3.4, 4.6, 0, 2.2)] if nm == 'w_front' else [], z1=H, m=wm, t=.12)
    # altar zone at back left (x<0), raised
    box('altar_dais', (4.6, 2.4, .15), (-2.5, Y1 - 1.25, .075), mat('MF_Dais', 0xffffff, 0, .5, tex='wood_walnut_col.jpg'), rt)
    r = random.Random(17)
    chrysanthemum_bank('mums_back', rt, -4.6, -.4, .6, 2.3, Y1 - .25, r, 0)
    for k in range(3): box(f'mum_step{k}', (4.2 - k * .8, .3, .2), (-2.5, Y1 - .45 - k * .3, .3 + k * .2), mat('MF_Step', 0xf4f2ee, 0, .6), rt)
    chrysanthemum_bank('mums_steps', rt, -4.2, -.8, .3, .62, Y1 - 1.0, r, 0)
    rbox('portrait_frame', (.7, .05, .9), (-2.5, Y1 - .6, 1.6), M_blackgloss(), rt, .01)
    plane_uv('portrait', .56, .74, (-2.5, Y1 - .63, 1.6), mat('MF_Portrait', 0xffffff, 0, .5, tex=_tex('mf_portrait.jpg', (280, 370), lambda im, d: (d.rectangle([0, 0, 280, 370], fill=(200, 200, 196)), d.ellipse([90, 60, 190, 180], fill=(150, 150, 146)), d.rectangle([60, 190, 220, 370], fill=(80, 80, 84))))), rt)
    for s in (-1, 1): stick(f'ribbon{s}', (-2.5 + s * .35, Y1 - .62, 2.05), (-2.5, Y1 - .62, 1.9), .012, M_blackmatte(), rt, 6)
    rbox('altar_table', (1.6, .6, .7), (-2.5, Y1 - 1.6, .5), mat('MF_AltarTable', 0xffffff, 0, .4, tex='wood_walnut_col.jpg'), rt, .01)
    candles = []
    for s in (-1, 1):
        cyl(f'candle{s}', .035, .3, (-2.5 + s * .55, Y1 - 1.6, .85), mat('MF_Candle', 0xf8f4ec, 0, .5), rt, 12)
        c = node(f'flame{s}', rt, (-2.5 + s * .55, Y1 - 1.6, 1.18))
        sphere(f'flame_m{s}', .018, (0, 0, 0), glow('MF_Flame', 0xffa040, 25), c, 8, 6, (1, 1, 2.0)); candles.append(c)
    lathe('incense_bowl', [(0, 0), (.08, 0), (.1, .07), (0, .07)], (-2.5, Y1 - 1.55, .85), mat('MF_Brass', 0xc8a050, .8, .3), rt, 20)
    for k in range(3): stick(f'incense{k}', (-2.52 + k * .02, Y1 - 1.55, .9), (-2.52 + k * .02 + .01, Y1 - 1.55, 1.15), .002, mat('MF_Incense', 0x5a3a2a, 0, .7), rt, 4)
    smoke = node('smoke', rt)
    puffs(smoke, (-2.5, Y1 - 1.55, 1.18), 5, 4.0, .9, .02, 'smoke_', spread=.03)
    for k in range(2): sphere(f'fruit_offer{k}', .05, (-2.85 + k * .12, Y1 - 1.6, .89), mat(f'MF_OfferFruit{k}', [0xd82a2a, 0xe8c040][k], 0, .4), rt, 12, 8)
    # wreath stands along left wall
    for k in range(3):
        g = node(f'wreath{k}', rt, (X0 + .35, -1.5 + k * 1.1, 0), (0, 0, -PI / 2))
        for sx in (-1, 1): stick(f'wr_leg{k}{sx}', (sx * .25, 0, 0), (0, 0, 1.4), .015, M_blackmatte(), g, 6)
        torus(f'wr_ring{k}', .32, .09, (0, 0, 1.6), mat('MF_Mum', 0xf8f8f2, 0, .7, ntex='fabric_gray_nrm.jpg', nstr=1.2), g, 24, 8).rotation_euler = (PI / 2, 0, 0)
        box(f'wr_ribbon{k}', (.1, .01, 1.0), (.15, -.06, 1.0), mat('MF_Ribbon', 0xf8f8f2, 0, .6), g)
        box(f'wr_ribbon2{k}', (.1, .01, 1.0), (-.15, -.06, 1.0), mat('MF_Ribbon', 0xf8f8f2, 0, .6), g)
    # condolence table near the door
    rbox('cond_table', (1.4, .6, .75), (3.2, Y0 + 1.2, .375), mat('MF_CondTable', 0xf4f2ee, 0, .5), rt, .01)
    rbox('guest_book', (.4, .3, .03), (3.0, Y0 + 1.2, .765), mat('MF_Book', 0x2a2a2e, 0, .6), rt, .004)
    rbox('envelope_box', (.4, .3, .4), (3.6, Y0 + 1.2, .95), mat('MF_EnvBox', 0xf4f2ee, 0, .4), rt, .01)
    plane_uv('env_label', .3, .12, (3.6, Y0 + 1.048, 1.0), mat('MF_EnvLabel', 0xffffff, 0, .5, tex=_tex('mf_env.jpg', (300, 120), sign_tex('부의함', (250, 250, 246), (30, 30, 30), (300, 120), 60))), rt, rot=(0, 0, PI))
    # dining area at right
    for k in range(4):
        tx = 1.6 + (k % 2) * 1.9; ty = -.4 + (k // 2) * 2.2
        rbox(f'dtable{k}', (1.6, .8, .03), (tx, ty, .32), mat('MF_DTable', 0xf2eee6, 0, .3), rt, .01)
        for sx in (-1, 1): box(f'dtable_leg{k}{sx}', (.04, .7, .3), (tx + sx * .7, ty, .15), M_satin(), rt)
        for j in range(4):
            cyl(f'cushion{k}{j}', .2, .05, (tx - .55 + (j % 2) * 1.1, ty + (-.65 if j < 2 else .65), .025), mat('MF_Cushion', 0x3a3a4a, 0, .8), rt, 4).rotation_euler = (0, 0, PI / 4)
        for j in range(3):
            lathe(f'bowl{k}{j}', [(0, 0), (.05, 0), (.07, .06), (0, .06)], (tx - .4 + j * .4, ty, .335), mat('MF_Bowl', 0xf4f4f0, 0, .2, coat=.6), rt, 16, close_top=False)
            cyl(f'soup{k}{j}', .06, .04, (tx - .4 + j * .4, ty, .34), mat('MF_Soup', 0xb83a1a, 0, .2), rt, 16)
        for j in range(2): rbox(f'plate{k}{j}', (.2, .14, .02), (tx - .2 + j * .4, ty + .25, .335), mat('MF_Plate', 0xf4f4f0, 0, .3), rt, .01)
        lathe(f'soju{k}', [(0, 0), (.033, 0), (.035, .14), (.03, .17), (.015, .2), (0, .2)], (tx + .6, ty - .2, .335), mat('MF_Soju', 0x1a8a3a, 0, .05, transm=.6, alpha=.8), rt, 12)
    rbox('shoe_shelf', (1.2, .35, .9), (X1 - .8, Y0 + .3, .45), mat('MF_Shelf', 0xffffff, 0, .5, tex='wood_walnut_col.jpg'), rt, .01)
    for k in range(3):
        g = node(f'screen{k}', rt, (.0, -1.0 + k * 1.2, 0), (0, 0, PI / 2))
        rbox(f'screen_frame{k}', (1.1, .04, 1.8), (0, 0, .9), mat('MF_Lattice', 0xffffff, 0, .5, tex='wood_walnut_col.jpg'), g, .01)
        box(f'screen_paper{k}', (1.0, .045, 1.7), (0, 0, .9), mat('MF_Paper', 0xf4ecd8, 0, .8, transm=.3), g)
    lights = node('lights', rt)
    for i in range(3):
        for j in range(2): box(f'panel{i}{j}', (1.0, 1.0, .04), (-3 + i * 3, -1.8 + j * 3.4, H - .03), glow('MF_Panel', 0xfff8ec, 4), lights)
    D_ = 4.0
    for k, c in enumerate(candles):
        clip(c, 'flicker', 'scale', [(t, (1, 1, 1 + .2 * math.sin(t * 13 + k * 2))) for t in [i * .1 for i in range(41)]])
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])

market.keep_origin = True
funeral.keep_origin = True
ASSETS = {'ka_set_market': market, 'ka_set_funeral': funeral}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
