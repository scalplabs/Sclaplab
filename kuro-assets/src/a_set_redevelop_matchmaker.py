"""Sets: a redevelopment demolition alley and a matchmaking agency.
ka_set_redevelop: a 철거촌 alley (26 x 16 m) in a redevelopment zone: rows of old cement-block and brick houses with
  slate roofs weighed down by tarps and tyres, boarded and broken windows, rusty iron gates, red spray marks, a
  half-demolished house with rubble and bent rebar, a steel site fence, an excavator, dumped furniture, utility
  poles with sagging wires and a flickering street lamp.  Union and protest banners use fictional names (KURO).
  Clips: 'illuminate', 'demolish' (the excavator swings its arm and a wall slab falls in dust), 'flicker' (street
  lamp), 'tarp' (roof tarps flap).
ka_set_matchmaker: KURO 인연 matchmaking agency (9 x 7 m): a backlit reception desk, a consultation table with a tablet
  of profile cards, a wall of wedding photo frames, a membership tier board, a brochure stand, a flower stand and a
  sofa corner behind a glass partition.  Clips: 'illuminate', 'profile' (the tablet flips through three profiles),
  'door' (glass door opens).
All names fictional (KURO).  run: python3 a_set_redevelop_matchmaker.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
from kit import *
from kit import uv_box, TEX
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, tile_tex, exec_chair, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def _png(name, size, draw):
    p = os.path.join(TEX, name)
    if not os.path.exists(p):
        im = Image.new('RGBA', size, (0, 0, 0, 0)); draw(im, ImageDraw.Draw(im)); im.save(p)
    return name

def spray_fn(kind):
    def fn(im, d):
        W, H_ = im.size; red = (200, 24, 20, 235); f = ImageFont.truetype(FK, int(H_ * .32))
        if kind == 0:
            d.ellipse([W * .1, H_ * .1, W * .9, H_ * .9], outline=red, width=14); d.text((W / 2, H_ / 2), '공가', font=f, fill=red, anchor='mm')
        elif kind == 1:
            d.line([(W * .1, H_ * .1), (W * .9, H_ * .9)], fill=red, width=22); d.line([(W * .9, H_ * .1), (W * .1, H_ * .9)], fill=red, width=22)
        elif kind == 2:
            d.text((W / 2, H_ / 2), '철거', font=ImageFont.truetype(FK, int(H_ * .55)), fill=red, anchor='mm')
        else:
            d.text((W / 2, H_ * .35), '3-27', font=f, fill=red, anchor='mm'); d.rectangle([W * .15, H_ * .62, W * .85, H_ * .7], fill=red)
        r = random.Random(kind)
        for _ in range(160):  # overspray drips
            x, y = r.randint(int(W * .1), int(W * .9)), r.randint(int(H_ * .2), int(H_ * .9))
            if im.getpixel((x, y))[3] > 0: d.line([(x, y), (x, y + r.randint(6, 40))], fill=red, width=3)
    return fn

def slate_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(150, 150, 144)); r = random.Random(3)
    for x in range(0, W, 16):
        d.rectangle([x, 0, x + 7, H_], fill=(126, 126, 120))
    for _ in range(40):
        x, y = r.randint(0, W), r.randint(0, H_); s = r.randint(20, 80); d.ellipse([x, y, x + s, y + s // 2], fill=(98, 104, 84))

def block_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(176, 172, 160)); r = random.Random(4)
    for row in range(8):
        y = row * H_ // 8; off = (row % 2) * W // 8
        d.line([(0, y), (W, y)], fill=(140, 136, 126), width=3)
        for x in range(-W // 8 + off, W, W // 4): d.line([(x, y), (x, y + H_ // 8)], fill=(140, 136, 126), width=3)
    for _ in range(30):
        x = r.randint(0, W); y = r.randint(int(H_ * .3), H_)
        for k in range(14): d.line([(x, y + k * 4), (x + r.randint(-2, 2), y + k * 4 + 4)], fill=(120, 112, 96), width=4)
    for _ in range(2000): d.point((r.randint(0, W), r.randint(0, H_)), fill=(150, 146, 134))

def house(name, rt, loc, rz, w, dd, h, wm, rr, broken=0):
    g = node(name, rt, loc, (0, 0, rz))
    op = [(.5, 1.4, 0, 2.0), (w - 1.9, w - .7, 1.0, 1.9)]
    wall(f'{name}_wf', (-w / 2, 0), (w / 2, 0), g, op, z1=h, m=wm, t=.2)
    wall(f'{name}_wl', (-w / 2, dd), (-w / 2, 0), g, [], z1=h, m=wm, t=.2)
    wall(f'{name}_wr', (w / 2, 0), (w / 2, dd), g, [], z1=h, m=wm, t=.2)
    wall(f'{name}_wb', (w / 2, dd), (-w / 2, dd), g, [], z1=h, m=wm, t=.2)
    for o in list(g.children):
        if o.type == 'MESH' and o.name.startswith(f'{name}_w'): uv_box(o, 2.0)
    box(f'{name}_dark', (w - .3, dd - .3, h - .05), (0, dd / 2, h / 2), mat('RD_Dark', 0x0a0a0a, 0, 1), g)
    rf = node(f'{name}_roof', g, (0, dd / 2, h), (rr.uniform(-.06, .06), .12 * (1 if rr.random() < .5 else -1), 0))
    uv_box(box(f'{name}_slate', (w + .5, dd + .5, .06), (0, 0, .1), mat('RD_Slate', 0xffffff, 0, .8, tex=_tex('rd_slate.jpg', (512, 512), slate_tex), ntex='concrete_nrm.jpg', nstr=1.0), rf), 1.0)
    tarp = None
    if rr.random() < .7:
        tarp = node(f'{name}_tarp', rf, (rr.uniform(-.6, .6), rr.uniform(-.5, .5), .14))
        box(f'{name}_tarp_s', (w * .55, dd * .6, .015), (0, 0, 0), mat('RD_Tarp', 0x2a5ad0, 0, .5, ntex='fabric_gray_nrm.jpg', nstr=1.5), tarp)
        for q in range(3): torus(f'{name}_tyre{q}', .26, .1, (rr.uniform(-w * .2, w * .2), rr.uniform(-dd * .2, dd * .2), .05), mat('RD_Tyre', 0x161616, 0, .7), tarp, 16, 8)
    # door: rusty iron gate
    box(f'{name}_gate', (.88, .05, 1.95), (-w / 2 + .95, -.13, .975), mat('RD_Rust', 0x6a3a22, .6, .7, ntex='concrete_nrm.jpg', nstr=1.2), g)
    for q in range(5): stick(f'{name}_gbar{q}', (-w / 2 + .6 + q * .17, -.17, .9), (-w / 2 + .6 + q * .17, -.17, 1.85), .012, mat('RD_Rust', 0x6a3a22, .6, .7), g, 6)
    # window: boarded or broken
    wx = w / 2 - 1.3
    if broken % 2 == 0:
        for q in range(3): box(f'{name}_board{q}', (1.3, .03, .2), (wx, -.13, 1.2 + q * .3), mat('RD_Board', 0x9a7a50, 0, .8, tex='wood_pine_col.jpg'), g, rot=(0, (q - 1) * .12, 0))
    else:
        for q in range(4):
            t = [(0, 0), (.3 + rr.random() * .2, 0), (rr.random() * .3, .3 + rr.random() * .3)]
            plane_uv(f'{name}_shard{q}', .25, .3, (wx - .4 + q * .25, -.05, 1.2 + rr.uniform(-.2, .4)), mat('RD_Glass', 0xb8c8c8, 0, .1, alpha=.5, double=True), g, rot=(0, rr.uniform(-1, 1), 0))
    box(f'{name}_meter', (.25, .12, .35), (w / 2 - .4, -.17, 1.5), mat('RD_Meter', 0x8a8a84, .4, .5), g)
    stick(f'{name}_pipe', (w / 2 - .4, -.19, 1.32), (w / 2 - .4, -.19, .1), .02, mat('RD_Pipe', 0xc8a040, .5, .5), g, 6)
    return g, tarp

def redevelop(rt):
    rr = random.Random(21)
    uv_box(box('ground', (26, 16, .1), (0, 0, -.05), mat('RD_Ground', 0xffffff, 0, .9, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=1.4), rt), 2.0)
    uv_box(box('alley', (26, 3.0, .02), (0, 0, .01), mat('RD_Asphalt', 0x5a5a58, 0, .85, ntex='concrete_nrm.jpg', nstr=1.6), rt), 2.0)
    for q in range(14): box(f'crack{q}', (rr.uniform(.6, 2.0), .02, .005), (rr.uniform(-12, 12), rr.uniform(-1.3, 1.3), .022), mat('RD_Crack', 0x1a1a1a, 0, .9), rt, rot=(0, 0, rr.uniform(-.6, .6)))
    wms = (mat('RD_Block', 0xffffff, 0, .9, tex=_tex('rd_block.jpg', (512, 512), block_tex), ntex='concrete_nrm.jpg', nstr=1.0),
           mat('RD_Brick', 0xc8b8a8, 0, .9, tex='brick_red_col.jpg', ntex='brick_red_nrm.jpg', nstr=.9),
           mat('RD_Cement', 0xb8b0a0, 0, .9, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=1.2))
    tarps = []; houses = []
    for k, x in enumerate((-10, -5.2, -.6)):
        g, t = house(f'hn{k}', rt, (x, 1.9, 0), 0, 4.2, 4.5, 2.7 + (k % 2) * .3, wms[k % 3], rr, k); houses.append(g); tarps.append(t)
    for k, x in enumerate((-10.4, -5.6, -1.0, 3.6, 8.4)):
        g, t = house(f'hs{k}', rt, (x, -1.9, 0), PI, 4.3, 4.6, 2.6 + (k % 3) * .25, wms[(k + 1) % 3], rr, k + 1); houses.append(g); tarps.append(t)
    sp = [mat(f'RD_Spray{q}', 0xffffff, 0, .7, tex=_png(f'rd_spray{q}.png', (400, 300), spray_fn(q)), tex_alpha=True) for q in range(4)]
    for k, (x, y, rz, q) in enumerate(((-11.0, 1.79, 0, 0), (-6.6, 1.79, 0, 2), (-1.3, 1.79, 0, 1), (-9.5, -1.79, PI, 3), (-4.6, -1.79, PI, 0), (.2, -1.79, PI, 2), (4.0, -1.79, PI, 1), (9.4, -1.79, PI, 0))):
        plane_uv(f'spray{k}', 1.1, .8, (x, y, 1.7 if q != 2 else 2.1), sp[q], rt, rot=(0, 0, rz))
    sign('rd_union', ['KURO 3구역 주택재개발정비사업조합', '이주 완료 세대는 출입을 삼가 주십시오'], 5.0, .9, (-7.6, -1.78, 2.4), (250, 246, 236), (20, 40, 110), rt, rot=(0, 0, PI), res=(1500, 270), emit=0)
    sign('rd_protest', ['강제철거 결사반대!', '생존권을 보장하라 · 3구역 세입자 대책위'], 3.0, .55, (-5.0, 1.78, 2.5), (255, 255, 255), (200, 20, 20), rt, res=(1300, 240), emit=0)
    # cleared lot with the half-demolished house and the excavator
    lot = mat('RD_Dirt', 0x8a7a60, 0, .95, ntex='concrete_nrm.jpg', nstr=2.0)
    uv_box(box('lot', (9, 6, .04), (7.5, 5.0, .02), lot, rt), 2.0)
    for q in range(10): box(f'fence{q}', (.95, .05, 2.0), (3.5 + q * 1.0, 1.95, 1.0), mat('RD_Fence', 0xeceae4, .3, .5), rt)
    for q in range(11): stick(f'fence_post{q}', (3.0 + q * 1.0, 1.92, 0), (3.0 + q * 1.0, 1.92, 2.05), .025, mat('RD_Post', 0x8a8a86, .6, .5), rt, 6)
    sign('rd_site', ['KURO 건설 · 3구역 해체공사', '공사기간 2027.01 ~ 2027.06 · 관계자 외 출입금지'], 3.6, .7, (6.0, 1.91, 1.2), (250, 200, 30), (20, 20, 20), rt, res=(1300, 250), emit=0)
    hd = node('ruin', rt, (11.0, 5.2, 0))
    wall('ruin_back', (-2.2, 2.2), (2.2, 2.2), hd, [], z1=2.8, m=wms[0], t=.2)
    wall('ruin_left', (-2.2, .2), (-2.2, 2.2), hd, [(.6, 1.6, .9, 1.9)], z1=2.8, m=wms[0], t=.2)
    wall('ruin_right', (2.2, -2.2), (2.2, 2.2), hd, [], z1=2.8, m=wms[0], t=.2)
    box('ruin_front_low', (4.4, .2, 1.0), (0, -2.2, .5), wms[0], hd)
    for o in list(hd.children):
        if o.type == 'MESH': uv_box(o, 2.0)
    box('ruin_wallpaper', (4.0, .02, 2.6), (0, 2.08, 1.35), mat('RD_Paper', 0xd8c8a0, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.5), hd)
    box('ruin_floor', (4.4, 4.4, .12), (0, 0, .06), mat('RD_Slab', 0xa8a498, 0, .9, ntex='concrete_nrm.jpg', nstr=1.4), hd)
    slab = node('ruin_slab', hd, (-2.2, -2.2, 0))  # the side wall segment the excavator pushes in
    uv_box(box('ruin_slab_w', (.2, 2.4, 2.4), (0, 1.2, 1.2), wms[0], slab), 2.0)
    for q in range(6): stick(f'ruin_rebar{q}', (-1.4 + q * .5, -2.2, 1.0), (-1.4 + q * .5 + rr.uniform(-.3, .3), -2.3 - rr.random() * .3, 1.4 + rr.random() * .5), .012, mat('RD_Rebar', 0x5a3a26, .7, .6), hd, 5)
    for q in range(60):
        x, y = rr.gauss(0, 1.3), rr.uniform(-3.4, -1.6); s_ = rr.uniform(.15, .55)
        rbox(f'rubble{q}', (s_, s_ * rr.uniform(.6, 1.2), s_ * .5), (x, y, s_ * .2 + rr.random() * .25), wms[q % 3], hd, .02, rot=(rr.uniform(-.6, .6), rr.uniform(-.6, .6), rr.uniform(0, PI)))
    dust = node('dust', hd, (-1.2, -1.0, .3)); puffs = []
    for q in range(14):
        p_ = node(f'dust{q}', dust, (rr.uniform(-1.2, 1.2), rr.uniform(-.6, .6), rr.uniform(0, .6)))
        sphere(f'dust{q}_s', .32, (0, 0, 0), mat('RD_Dust', 0xb0a080, 0, 1, alpha=.22), p_, 12, 8); puffs.append(p_)
    # excavator
    yel = mat('RD_ExYellow', 0xf0b018, .2, .45, coat=.3); blk = mat('RD_ExBlack', 0x1a1a1a, .3, .6)
    ex = node('excavator', rt, (5.0, 4.4, 0), (0, 0, PI / 2))
    for sx in (-1, 1):
        rbox(f'ex_track{sx}', (.6, 3.4, .75), (sx * 1.0, 0, .375), blk, ex, .3)
        for q in range(5): cyl(f'ex_wheel{sx}{q}', .2, .62, (sx * 1.0 - .31, -1.2 + q * .6, .3), mat('RD_ExSteel', 0x4a4a4a, .7, .4), ex, 14, rot=(0, PI / 2, 0))
    cyl('ex_ring', .7, .2, (0, 0, .75), blk, ex, 24)
    body = node('ex_body', ex, (0, 0, .95))
    rbox('ex_house', (2.4, 2.6, .9), (0, .4, .45), yel, body, .08)
    rbox('ex_counter', (2.4, .5, .7), (0, 1.75, .4), yel, body, .15)
    rbox('ex_cab', (.95, 1.0, 1.3), (-.65, -.45, 1.5), yel, body, .06)
    for nm, sz, lc in (('ex_cab_front', (.8, .02, 1.0), (-.65, -.96, 1.55)), ('ex_cab_side', (.02, .8, .9), (-1.13, -.45, 1.55))):
        box(nm, sz, lc, mat('RD_ExGlass', 0x2a3a44, .2, .05, coat=1), body)
    sign('ex_logo', ['KURO 중공업'], 1.2, .25, (1.21, .4, .6), (240, 176, 24), (20, 20, 20), body, rot=(0, 0, PI / 2), res=(600, 125), emit=0)
    stick('ex_exhaust', (.7, 1.1, .9), (.7, 1.1, 1.4), .05, blk, body, 10)
    boom = node('ex_boom', body, (.25, -.8, .8), (.0, 0, 0))
    stick('ex_boom_a', (0, 0, 0), (0, -1.8, 1.9), .2, yel, boom, 12); stick('ex_boom_b', (0, -1.8, 1.9), (0, -3.4, 1.8), .18, yel, boom, 12)
    stick('ex_cyl', (0, -.4, -.3), (0, -1.6, 1.4), .07, M_chrome(), boom, 10)
    arm = node('ex_arm', boom, (0, -3.4, 1.8), (.5, 0, 0))
    stick('ex_arm_s', (0, 0, 0), (0, -.4, -2.3), .14, yel, arm, 12)
    bucket = node('ex_bucket', arm, (0, -.4, -2.3), (-.4, 0, 0))
    rbox('ex_bk', (.9, .5, .55), (0, -.25, -.2), blk, bucket, .08)
    for q in range(5): rbox(f'ex_tooth{q}', (.08, .14, .06), (-.36 + q * .18, -.55, -.42), mat('RD_ExSteel', 0x4a4a4a, .7, .4), bucket, .02)
    # dumped furniture
    rbox('old_sofa', (1.8, .8, .45), (-3.0, -.8, .25), mat('RD_Sofa', 0x6a4a3a, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1.2), rt, .1, rot=(0, 0, .15))
    rbox('old_sofa_back', (1.8, .25, .6), (-3.0, -1.15, .65), mat('RD_Sofa', 0x6a4a3a, 0, .9), rt, .1, rot=(0, 0, .15))
    rbox('old_mattress', (1.0, .2, 1.9), (2.6, -1.5, .9), mat('RD_Mattress', 0xd8d0c0, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1.0), rt, .06, rot=(.25, 0, 0))
    rbox('old_fridge', (.65, .65, 1.6), (-8.0, -1.2, .7), mat('RD_Fridge', 0xd8d4c8, .1, .4), rt, .04, rot=(.0, .35, .3))
    for q in range(5): rbox(f'trash_bag{q}', (.5, .45, .5), (1.8 + q * .4, 1.5 - (q % 2) * .25, .22), mat('RD_Bag', (0x2a2a2a, 0x3a5aa0)[q % 2], 0, .3, coat=.5), rt, .18)
    # utility poles and sagging wires
    wm_ = mat('RD_Wire', 0x111111, 0, .6)
    poles = [(-8.0, -1.65), (1.5, -1.65), (10.5, -1.65)]
    for k, (x, y) in enumerate(poles):
        cyl(f'pole{k}', .14, 8.0, (x, y, 0), mat('RD_Pole', 0x9a9890, 0, .8, ntex='concrete_nrm.jpg', nstr=1.0), rt, 14)
        box(f'pole{k}_arm', (1.6, .1, .1), (x, y, 7.4), mat('RD_Pole', 0x9a9890, 0, .8), rt)
        cyl(f'pole{k}_tr', .25, .7, (x + .5, y + .3, 6.2), mat('RD_Trans', 0x6a6a64, .4, .5), rt, 14)
    for a, b in zip(poles[:-1], poles[1:]):
        for q, dz in enumerate((7.45, 7.0, 6.6, 6.0)):
            pts = [(a[0] + (b[0] - a[0]) * t, a[1] + q * .1 - .15, dz - 1.1 * math.sin(t * PI)) for t in [i / 8 for i in range(9)]]
            for i in range(8): stick(f'wire{a[0]}{q}{i}', pts[i], pts[i + 1], .01, wm_, rt, 4)
    # street lamp
    stick('lamp_post', (-2.4, 1.6, 0), (-2.4, 1.6, 4.5), .06, mat('RD_LampPost', 0x4a4a46, .6, .5), rt, 10)
    stick('lamp_arm', (-2.4, 1.6, 4.5), (-2.4, .9, 4.7), .04, mat('RD_LampPost', 0x4a4a46, .6, .5), rt, 8)
    box('lamp_head', (.25, .5, .1), (-2.4, .8, 4.65), mat('RD_LampPost', 0x4a4a46, .6, .5), rt)
    lights = node('lights', rt)
    box('lamp_glow', (.2, .42, .02), (-2.4, .8, 4.59), glow('RD_Lamp', 0xffc070, 30), lights)
    # a holdout tenant's lit window, and the new apartment towers looming behind
    hw = hn_win = houses[2]
    box('holdout_glow', (1.0, .02, .75), (houses[1].location.x + 4.2 / 2 - 1.3, 1.95, 1.45), glow('RD_Holdout', 0xffc880, 6), lights)
    box('holdout_curtain', (.45, .02, .8), (houses[1].location.x + 4.2 / 2 - 1.55, 1.93, 1.45), mat('RD_Curtain', 0xc8a070, 0, .9, alpha=.85), rt)
    def tower_tex(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(222, 222, 218)); r = random.Random(8)
        for y in range(10, H_, 26):
            for x in range(8, W, 30): d.rectangle([x, y, x + 20, y + 14], fill=(60, 74, 90) if r.random() < .8 else (150, 160, 170))
        d.rectangle([0, 0, W, 20], fill=(60, 80, 140))
    tm_ = mat('RD_Tower', 0xa8acb0, 0, .7, tex=_tex('rd_tower.jpg', (512, 1024), tower_tex))
    for k, (x, y, hh) in enumerate(((-9, 13, 34), (-2, 15, 40), (6, 13.5, 30), (13, 15, 37), (-15, 9, 28))):
        uv_box(box(f'tower{k}', (6, 3.5, hh), (x, y, hh / 2), tm_, rt), 8.0)
        sign(f'tower{k}_brand', ['KURO 하이츠'], 3.5, .9, (x, y - 1.76, hh - 1.2), (60, 80, 140), (255, 255, 255), rt, res=(700, 180), emit=.8)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    fk = [(0, (1, 1, 1))]
    for t, on in ((.4, 0), (.5, 1), (.55, 0), (.7, 1), (1.9, 1), (2.0, 0), (2.3, 0), (2.35, 1), (2.45, 0), (2.6, 1), (D_, 1)):
        fk.append((t, (1, 1, 1) if on else OFF))
    clip(lights, 'flicker', 'scale', fk)
    clip(body, 'demolish', 'rotation_euler', [(0, (0, 0, 0)), (.8, (0, 0, .25)), (1.6, (0, 0, .25)), (2.2, (0, 0, -.1)), (D_, (0, 0, 0))])
    clip(boom, 'demolish', 'rotation_euler', [(0, (0, 0, 0)), (.8, (-.35, 0, 0)), (1.3, (.1, 0, 0)), (1.6, (.15, 0, 0)), (D_, (0, 0, 0))])
    clip(arm, 'demolish', 'rotation_euler', [(0, (.5, 0, 0)), (.8, (.1, 0, 0)), (1.3, (.75, 0, 0)), (D_, (.5, 0, 0))])
    clip(bucket, 'demolish', 'rotation_euler', [(0, (-.4, 0, 0)), (.8, (-.9, 0, 0)), (1.3, (.3, 0, 0)), (D_, (-.4, 0, 0))])
    clip(slab, 'demolish', 'rotation_euler', [(0, (0, 0, 0)), (1.3, (0, 0, 0)), (2.0, (0, PI / 2 - .05, 0)), (D_, (0, PI / 2 - .05, 0))])
    clip(slab, 'demolish', 'location', [(0, (-2.2, -2.2, 0)), (1.3, (-2.2, -2.2, 0)), (2.0, (-2.1, -2.2, .12)), (D_, (-2.1, -2.2, .12))])
    for p_ in puffs:
        t0 = 1.9 + rr.random() * .2
        clip(p_, 'demolish', 'scale', [(0, OFF), (t0, OFF), (t0 + .3, (1, 1, 1)), (t0 + 1.4, (2.2, 2.2, 1.8)), (D_, (2.6, 2.6, 2.0))])
        clip(p_, 'demolish', 'location', [(0, tuple(p_.location)), (t0, tuple(p_.location)), (D_, (p_.location.x * 1.6, p_.location.y - .4, p_.location.z + 1.2))])
        clip(p_, 'illuminate', 'scale', [(0, OFF), (D_, OFF2)])
        p_.scale = OFF
    for k, t in enumerate(x for x in tarps if x is not None):
        ph = k * .9
        clip(t, 'tarp', 'rotation_euler', [(s, (.06 * math.sin(s * 5 + ph), .04 * math.sin(s * 3.7 + ph), 0)) for s in [i / 8 for i in range(33)]])
    return rt

def profile_fn(k):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(250, 246, 242))
        d.rectangle([0, 0, W, 70], fill=(200, 80, 110)); d.text((24, 18), 'KURO 인연 · 프로필 매칭', font=ImageFont.truetype(FK, 30), fill=(255, 255, 255))
        cols = ((230, 200, 190), (200, 214, 232), (214, 226, 200))[k]
        d.rounded_rectangle([30, 100, 300, 420], 20, fill=cols)
        d.ellipse([110, 150, 220, 260], fill=(250, 246, 242)); d.ellipse([75, 270, 255, 430], fill=(250, 246, 242))
        info = (('회원 A-0317', '34세 · 168cm', '연구직 · 서울', '취미: 등산, 요리'), ('회원 B-1042', '36세 · 179cm', '공무원 · 경기', '취미: 독서, 테니스'), ('회원 C-0788', '33세 · 162cm', '디자이너 · 서울', '취미: 여행, 사진'))[k]
        for i, t in enumerate(info): d.text((340, 120 + i * 70), t, font=ImageFont.truetype(FK, 40 if i == 0 else 32), fill=(40, 40, 50))
        d.rounded_rectangle([340, 400, 700, 460], 14, fill=(200, 80, 110)); d.text((520, 430), f'매칭 적합도 {(92, 87, 95)[k]}%', font=ImageFont.truetype(FK, 30), fill=(255, 255, 255), anchor='mm')
    return fn

def frame_fn(k):
    def fn(im, d):
        W, H_ = im.size; r = random.Random(k)
        top = ((236, 210, 200), (210, 220, 236), (226, 236, 214), (240, 226, 200))[k % 4]
        for y in range(H_): d.line([(0, y), (W, y)], fill=tuple(int(c * (1 - .25 * y / H_)) for c in top))
        for q, x in enumerate((W * .38, W * .62)):  # two soft silhouettes: suit and dress
            c = (40, 40, 50) if q == 0 else (250, 250, 250)
            d.ellipse([x - 26, H_ * .25, x + 26, H_ * .25 + 56], fill=(220, 190, 170))
            d.polygon([(x - 50, H_), (x - 40, H_ * .42), (x + 40, H_ * .42), (x + 50 + q * 40, H_)], fill=c)
    return fn

def matchmaker(rt):
    X0, X1, Y0, Y1, H = -4.5, 4.5, -3.5, 3.5, 2.9
    uv_box(box('floor', (9, 7, .04), (0, 0, -.02), mat('MM_Floor', 0xffffff, 0, .25, tex=_tex('mm_floor.jpg', (512, 512), tile_tex((236, 230, 222), (214, 208, 200), 3)), coat=.6), rt), 1.6)
    box('ceiling', (9, 7, .04), (0, 0, H + .02), mat('MM_Ceil', 0xf6f4f0, 0, .9), rt)
    wm = mat('MM_Wall', 0xf0e6e0, 0, .7)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), [(1.0, 6.0, .9, 2.5)]), ('w_front', (X0, Y0), (X1, Y0), [(5.6, 7.0, 0, 2.3)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('win', (.02, 5.0, 1.6), (X1, -1.0, 1.7), mat('MM_Win', 0xdcecf8, 0, .03, transm=.9, alpha=.2), rt)
    box('wainscot', (9, .03, .9), (0, Y1 - .075, .45), mat('MM_Wain', 0xffffff, 0, .4, coat=.3), rt)
    # backlit reception
    box('reception', (2.6, .7, 1.05), (-2.6, -2.6, .525), mat('MM_Desk', 0xffffff, 0, .3, coat=.6), rt)
    box('reception_top', (2.7, .8, .04), (-2.6, -2.6, 1.07), mat('MM_Marble', 0xf4f0ea, 0, .15, tex='concrete_col.jpg', coat=.8), rt)
    sign('mm_logo', ['KURO 인연', '결혼정보 · 커플매니저 상담'], 2.4, .6, (-2.6, Y1 - .09, 2.2), (200, 80, 110), (255, 255, 255), rt, res=(1200, 300), emit=1.0)
    exec_chair('mm_recep_chair', rt, (-2.6, -2.05, 0), 0, 0x5a3a2a)
    # consultation table
    tm = mat('MM_Table', 0xffffff, 0, .3, tex='wood_walnut_col.jpg', coat=.5)
    cyl('ct_top', .7, .04, (.6, .3, .72), tm, rt, 40)
    cyl('ct_post', .06, .72, (.6, .3, 0), M_satin(), rt, 12)
    cyl('ct_foot', .35, .02, (.6, .3, 0), M_satin(), rt, 24)
    for k, rz in enumerate((PI / 2, -PI / 2)):
        exec_chair(f'ct_chair{k}', rt, (.6 + (1 if k == 0 else -1) * -1.0, .3, 0), rz, 0x5a3a2a, 1.05)
    tb = node('tablet', rt, (.55, .3, .74), (0, 0, -PI / 2 + .3))
    rbox('tab_body', (.26, .18, .012), (0, 0, .006), M_blackgloss(), tb, .01)
    tb2 = node('tab_stand', tb, (0, .02, .012), (-1.1, 0, 0))
    scr = []
    for k in range(3):
        sc = plane_uv(f'tab_scr{k}', .24, .16, (0, -.007, .09), mat(f'MM_Prof{k}', 0xffffff, 0, .3, tex=_tex(f'mm_prof{k}.jpg', (720, 480), profile_fn(k)), emit=0xffffff, emit_s=.9, emit_tex=True), tb2, rot=(0, 0, 0))
        scr.append(sc)
    rbox('tab_panel', (.26, .012, .18), (0, 0, .09), M_blackgloss(), tb2, .01)
    for q in range(2): cyl(f'cup{q}', .04, .09, (.35 + q * .5, .55 - q * .5, .76), mat('MM_Cup', 0xfafaf6, 0, .2, coat=.8), rt, 16)
    rbox('contract', (.21, .297, .004), (.85, .1, .762), mat('MM_Paper', 0xfafaf6, 0, .7), rt, .001, rot=(0, 0, .3))
    stick('mm_pen', (.75, -.05, .766), (.9, .05, .766), .005, mat('MM_Gold', 0xd8b060, 1, .25), rt, 6)
    # wedding photo wall (left)
    fmat = mat('MM_FrameGold', 0xd8b878, .9, .3)
    for k in range(6):
        y = -1.6 + (k % 3) * 1.25; z = 1.2 + (k // 3) * .8
        box(f'frame{k}', (.04, .82, .64), (X0 + .08, y, z), fmat, rt)
        plane_uv(f'photo{k}', .72, .54, (X0 + .105, y, z), mat(f'MM_Photo{k}', 0xffffff, 0, .4, tex=_tex(f'mm_photo{k}.jpg', (480, 360), frame_fn(k))), rt, rot=(0, 0, PI / 2))
    sign('mm_wall_t', ['성혼 회원 이야기'], 1.4, .2, (X0 + .07, -.35, 2.6), (250, 246, 242), (160, 60, 90), rt, rot=(0, 0, PI / 2), res=(700, 100), emit=0)
    # tier board on the back wall
    sign('mm_tiers', ['회원 등급 안내', '다이아 · 플래티넘 · 골드 · 실버', '전담 커플매니저 1:1 매칭'], 2.0, 1.0, (1.8, Y1 - .085, 1.6), (40, 34, 44), (236, 210, 160), rt, res=(1000, 500), fs=56, emit=.4)
    # brochure stand and flowers
    bs = node('brochure', rt, (-1.0, -3.2, 0))
    stick('bs_post', (0, 0, 0), (0, 0, 1.2), .02, M_satin(), bs, 8)
    for q in range(3):
        box(f'bs_shelf{q}', (.45, .12, .01), (0, -.03, .6 + q * .25), M_satin(), bs)
        box(f'bs_book{q}', (.2, .01, .26), (-.1, -.06, .73 + q * .25), mat(f'MM_Bro{q}', (0xc85070, 0xf0d0d8, 0x40304a)[q], 0, .4), bs, rot=(-.2, 0, 0))
        box(f'bs_book{q}b', (.2, .01, .26), (.12, -.06, .73 + q * .25), mat(f'MM_Bro{(q + 1) % 3}', (0xc85070, 0xf0d0d8, 0x40304a)[(q + 1) % 3], 0, .4), bs, rot=(-.2, 0, 0))
    fl = node('flowers', rt, (-1.2, Y1 - .4, 0))
    cyl('fl_stand', .14, .9, (0, 0, 0), mat('MM_Stand', 0xfafaf6, 0, .3, coat=.6), fl, 20)
    rr = random.Random(5)
    for q in range(18):
        a = rr.uniform(0, 2 * PI); rad = rr.uniform(0, .18)
        sphere(f'fl_bloom{q}', .05, (math.cos(a) * rad, math.sin(a) * rad, 1.05 + rr.uniform(0, .25)), mat(f'MM_Bloom{q % 3}', (0xf0a0b8, 0xfafaf6, 0xe86080)[q % 3], 0, .6), fl, 10, 8)
    for q in range(10):
        a = rr.uniform(0, 2 * PI); stick(f'fl_stem{q}', (0, 0, .9), (math.cos(a) * .15, math.sin(a) * .15, 1.15), .005, mat('MM_Stem', 0x3a7a3a, 0, .6), fl, 4)
    # sofa corner behind a glass partition
    box('glass_part', (.02, 2.6, 2.2), (2.4, 2.1, 1.1), mat('MM_Glass', 0xeef4f8, 0, .03, transm=.95, alpha=.18, double=True), rt)
    box('glass_frost', (.025, 2.6, .3), (2.4, 2.1, 1.25), mat('MM_Frost', 0xf8f0f2, 0, .6, alpha=.8), rt)
    sm = mat('MM_Sofa', 0xe8d8d0, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.5)
    rbox('sofa_seat', (.8, 2.0, .42), (X1 - .55, 2.1, .21), sm, rt, .06)
    rbox('sofa_back', (.22, 2.0, .5), (X1 - .2, 2.1, .62), sm, rt, .06)
    for q in range(2): rbox(f'cushion{q}', (.16, .4, .36), (X1 - .32, 1.6 + q * 1.0, .6), mat('MM_Cush', 0xc85070, 0, .8), rt, .06, rot=(0, -.2, 0))
    cyl('side_table', .3, .04, (3.2, 2.1, .45), tm, rt, 24); cyl('side_post', .03, .45, (3.2, 2.1, 0), M_satin(), rt, 10)
    plant('mm_plant', rt, (X1 - .4, -3.1, 0), 1.1)
    dr = node('door', rt, (X0 + 5.6, Y0, 0))
    box('door_glass', (1.38, .02, 2.25), (.69, 0, 1.125), mat('MM_Glass', 0xeef4f8, 0, .03, transm=.95, alpha=.18, double=True), dr)
    stick('door_handle', (1.25, -.05, .8), (1.25, -.05, 1.4), .014, mat('MM_Gold', 0xd8b060, 1, .25), dr, 8)
    lights = node('lights', rt)
    for x in (-2.5, 0, 2.5):
        for y in (-1.5, 1.5): cyl(f'dl{x}{y}', .1, .02, (x, y, H - .02), glow('MM_Down', 0xfff0e0, 14), lights, 16)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, sc in enumerate(scr):
        keys = [(0, (1, 1, 1) if k == 0 else OFF)]
        for q in range(3):
            on = (q == k); t0 = q * 1.3
            keys += [(t0 + .02, (1, 1, 1) if on else OFF), (t0 + 1.28, (1, 1, 1) if on else OFF)]
        keys.append((D_, (1, 1, 1) if k == 0 else OFF2))
        clip(sc, 'profile', 'scale', keys)
        if k: sc.scale = OFF
    clip(dr, 'door', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (1.8, (0, 0, -1.3)), (3.0, (0, 0, -1.3)), (D_, (0, 0, 0))])
    return rt

for f in (redevelop, matchmaker): f.keep_origin = True
ASSETS = {'ka_set_redevelop': redevelop, 'ka_set_matchmaker': matchmaker}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
