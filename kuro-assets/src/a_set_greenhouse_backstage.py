"""Walk-in sets: a glass botanical greenhouse and an idol concert backstage dressing room.
ka_set_botanical: KURO 식물원 glasshouse (about 16 x 10 m, 7 m high): a curved glass-and-steel roof, a brick path with
  raised planting beds, palms, banana plants, ferns and flowering shrubs, a small bridge over a stream, hanging baskets, a
  white iron bench, a misting system and sunbeams.  Clips: 'mist' (misting puffs), 'sway' (palms sway), 'illuminate'.
ka_set_backstage: KURO 공연장 대기실 (about 7 x 5 m): a row of makeup mirrors with bulbs, chairs and a counter of cosmetics,
  a stage costume rack with sequinned jackets, a sofa with a snack table and bottled water, a monitor showing the stage
  feed, in-ear packs and microphones on a table, a door with a 'KURO' group name and 'on air' light, and lockers.
  Clips: 'illuminate', 'onair' (on-air light comes on), 'monitor' (stage feed flickers).
All names fictional (KURO).  run: python3 a_set_greenhouse_backstage.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, exec_chair

PI = math.pi
OFF = (.001, .001, .001)

def palm(name, parent, loc, h, sways):
    g = node(name, parent, loc)
    for q in range(8): cyl(f'{name}_seg{q}', .18 - q * .01, h / 8 + .02, (0, 0, q * h / 8 + h / 16), mat('BT_Trunk', 0x8a6a48, 0, .9), g, 10)
    top = node(f'{name}_crown', g, (0, 0, h))
    for q in range(9):
        a = q * 2 * PI / 9
        fr = node(f'{name}_frond{q}', top, (0, 0, 0), (.9, 0, a))
        box(f'{name}_frond{q}_m', (.06, 2.2, .01), (0, 1.1, 0), mat('BT_Palm', 0x3a8a3a, 0, .7, double=True), fr, rot=(-.4, 0, 0))
        for k in range(8): box(f'{name}_leaf{q}_{k}', (.5, .1, .005), (0, .3 + k * .25, -.05 - k * .03), mat('BT_Palm', 0x3a8a3a, 0, .7, double=True), fr, rot=(-.4, 0, .5))
    sways.append(top)
    return g

def botanical(rt):
    L, W, H = 16, 10, 7
    box('floor', (L, W, .04), (0, 0, -.02), mat('BT_Soil', 0x5a4030, 0, .95, ntex='sand_nrm.jpg', nstr=1.5), rt)
    box('path', (L, 1.6, .05), (0, 0, .02), mat('BT_Brick', 0xffffff, 0, .85, tex='brick_red_col.jpg', ntex='brick_red_nrm.jpg', nstr=.8), rt)
    uv_box(rt.children[-1], 1.5)
    steel = mat('BT_Steel', 0xf0f0ec, .5, .35)
    gl = mat('BT_Glass', 0xe8f4f0, 0, .02, transm=.95, alpha=.08)
    for sx in (-1, 1):
        box(f'wall_glass{sx}', (L, .03, 3.5), (0, sx * W / 2, 1.75), gl, rt)
        for k in range(17): stick(f'col{sx}{k}', (-L / 2 + k * 1.0, sx * W / 2, 0), (-L / 2 + k * 1.0, sx * W / 2, 3.5), .04, steel, rt, 6)
    for ex in (-1, 1): box(f'end_glass{ex}', (.03, W, 3.5), (ex * L / 2, 0, 1.75), gl, rt)
    # curved roof
    for k in range(17):
        x = -L / 2 + k * 1.0
        torus(f'rib{k}', W / 2, .04, (x, 0, 3.5), steel, rt, 24, 6, rot=(PI / 2, 0, PI / 2), arc=PI)
    verts = []; faces = []; n = 20
    for i in range(n + 1):
        a = PI * i / n; y = -W / 2 * math.cos(a); z = 3.5 + (H - 3.5) * math.sin(a)
        verts += [(-L / 2, y, z), (L / 2, y, z)]
    for i in range(n): faces.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    me = bpy.data.meshes.new('roof_glass'); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new('roof_glass', me); bpy.context.collection.objects.link(o); o.parent = rt; o.data.materials.append(gl)
    for i in range(1, 6): stick(f'purlin{i}', (-L / 2, -W / 2 * math.cos(PI * i / 6), 3.5 + 3.5 * math.sin(PI * i / 6)), (L / 2, -W / 2 * math.cos(PI * i / 6), 3.5 + 3.5 * math.sin(PI * i / 6)), .03, steel, rt, 6)
    # beds + plants
    for sx in (-1, 1):
        for k in range(3):
            x = -5.5 + k * 5.5
            box(f'bed{sx}{k}', (4.6, 3.0, .45), (x, sx * 2.6, .22), mat('BT_BedBrick', 0x9a5a3a, 0, .85), rt)
            box(f'bed_soil{sx}{k}', (4.4, 2.8, .02), (x, sx * 2.6, .46), mat('BT_Soil', 0x5a4030, 0, .95), rt)
    sways = []
    for k, (x, y, h) in enumerate(((-6, 3, 5.5), (0, -3.2, 6.2), (6, 2.8, 5.0), (-3, -2.2, 4.2), (4, -2.6, 4.6))):
        palm(f'palm{k}', rt, (x, y, .46), h, sways)
    r = random.Random(4)
    for k in range(40):
        sx = r.choice((-1, 1)); x = r.uniform(-7.5, 7.5); y = sx * r.uniform(1.4, 4.0)
        kind = k % 4; base = .46
        g = node(f'plant{k}', rt, (x, y, base))
        if kind == 0:  # fern
            for q in range(7): box(f'fern{k}_{q}', (.08, .9, .01), (0, .4, .2), mat('BT_Fern', 0x2e7a2a, 0, .7, double=True), g, rot=(-.7, 0, q * .9))
        elif kind == 1:  # banana
            stick(f'ban{k}_st', (0, 0, 0), (0, 0, 1.4), .06, mat('BT_BanStem', 0x6a8a3a, 0, .7), g, 8)
            for q in range(5): box(f'ban{k}_{q}', (.5, 1.5, .01), (0, .7, 1.4), mat('BT_Banana', 0x4a9a3a, 0, .6, double=True), g, rot=(-.6, 0, q * 1.26))
        elif kind == 2:  # flowering shrub
            sphere(f'shrub{k}', .45, (0, 0, .35), mat('BT_Shrub', 0x3a7a3a, 0, .85), g, 12, 8, scale=(1.2, 1.2, .8))
            for q in range(10):
                c = (0xe84a7a, 0xf0c020, 0xf07a30, 0xc040c0)[k % 4]
                sphere(f'flower{k}_{q}', .06, (.4 * math.cos(q * .63), .4 * math.sin(q * .63), .5 + .1 * math.sin(q)), mat(f'BT_Flower{c:06x}', c, 0, .5), g, 6, 4)
        else:
            sphere(f'mono{k}', .3, (0, 0, .5), mat('BT_Monstera', 0x2e6a32, 0, .7), g, 10, 8, scale=(1.5, 1.5, 1.2))
    # stream + bridge
    box('stream', (2.0, W - .2, .03), (3.0, 0, .01), mat('BT_Water', 0x3a7a8a, 0, .03, coat=1, transm=.4), rt)
    br = node('bridge', rt, (3.0, 0, 0))
    for q in range(9):
        t = q / 8; z = .05 + .4 * math.sin(t * PI)
        box(f'br_plank{q}', (.3, 1.6, .06), (-1.2 + t * 2.4, 0, z), mat('BT_BridgeWood', 0xffffff, 0, .6, tex='wood_pine_col.jpg'), br)
    for s in (-1, 1):
        for q in range(5):
            t = q / 4; stick(f'br_rail_post{s}{q}', (-1.2 + t * 2.4, s * .78, .05 + .4 * math.sin(t * PI)), (-1.2 + t * 2.4, s * .78, .95 + .4 * math.sin(t * PI)), .02, mat('BT_Iron', 0x2a2a2a, .5, .5), br, 6)
    # bench + baskets
    bn = node('bench', rt, (-2.5, -.95, 0))
    iron = mat('BT_WhiteIron', 0xf4f4f0, .4, .4)
    box('bn_seat', (1.4, .45, .04), (0, 0, .45), iron, bn); box('bn_back', (1.4, .04, .4), (0, .22, .72), iron, bn)
    for sx in (-1, 1): stick(f'bn_leg{sx}', (sx * .65, 0, 0), (sx * .65, 0, .45), .025, iron, bn, 6)
    for k in range(6):
        x = -6 + k * 2.4
        stick(f'basket_chain{k}', (x, 0, 6.8), (x, 0, 4.6), .006, M_satin(), rt, 4)
        lathe(f'basket{k}', [(0, 0), (.25, .05), (.3, .25), (0, .2)], (x, 0, 4.4), mat('BT_Basket', 0x8a6a3a, 0, .8), rt, 14)
        for q in range(6): sphere(f'basket{k}_trail{q}', .1, (.3 * math.cos(q), .3 * math.sin(q), 4.4 - q % 3 * .15), mat('BT_Trail', 0x3a8a3a, 0, .7), rt, 6, 4)
    mist = node('mist', rt)
    for k in range(8): sphere(f'mist{k}', .8, (-6 + k * 1.8, (k % 2 - .5) * 4, 3.0), mat('BT_Mist', 0xffffff, 0, 1, alpha=.08), mist, 10, 6)
    mist.scale = OFF
    lights = node('lights', rt)
    for k in range(6): sphere(f'lamp{k}', .08, (-6 + k * 2.4, 0, 4.35), glow('BT_Lamp', 0xffd8a0, 20), lights, 8, 6)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(mist, 'mist', 'scale', [(0, OFF), (.5, OFF), (1.0, (1, 1, 1)), (2.5, (1.3, 1.3, 1.3)), (3.0, OFF), (D_, OFF)])
    for q, s in enumerate(sways): clip(s, 'sway', 'rotation_euler', [(t, (.05 * math.sin(t * 1.6 + q), .04 * math.cos(t * 1.3 + q), 0)) for t in [i * .25 for i in range(17)]])
    return rt

def backstage(rt):
    X0, X1, Y0, Y1, H = -3.5, 3.5, -2.5, 2.5, 2.7
    box('floor', (7, 5, .04), (0, 0, -.02), mat('BS2_Floor', 0x2a2a2e, 0, .4, coat=.4), rt)
    box('ceiling', (7, 5, .04), (0, 0, H + .02), mat('BS2_Ceil', 0x1a1a1e, 0, .8), rt)
    wm = mat('BS2_Wall', 0xe8e4e8, 0, .7)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [(5.6, 6.6, 0, 2.2)], z1=H, m=wm, t=.12)
    # makeup mirrors along back wall
    box('mk_counter', (5.6, .55, .05), (-.4, Y1 - .3, .78), mat('BS2_Counter', 0xf4f4f0, 0, .3, coat=.5), rt)
    box('mk_cab', (5.6, .5, .74), (-.4, Y1 - .3, .37), mat('BS2_Cab', 0x2a2a2e, 0, .4), rt)
    bulbs = node('mirror_bulbs', rt)
    for k in range(3):
        x = -2.3 + k * 1.9
        box(f'mirror{k}', (1.5, .02, 1.0), (x, Y1 - .065, 1.45), mat('BS2_Mirror', 0xffffff, 1, .02), rt)
        for q in range(7): sphere(f'mb{k}_t{q}', .035, (x - .75 + q * .25, Y1 - .08, 2.0), glow('BS2_Bulb', 0xfff0d0, 30), bulbs, 8, 6)
        for s in (-1, 1):
            for q in range(4): sphere(f'mb{k}_s{s}{q}', .035, (x + s * .8, Y1 - .08, 1.05 + q * .27), glow('BS2_Bulb', 0xfff0d0, 30), bulbs, 8, 6)
        exec_chair(f'mk_chair{k}', rt, (x, Y1 - 1.0, 0), PI, 0x1a1410, 1.0)
        r_ = random.Random(k)
        for q in range(8):
            c = (0xd82a4a, 0xf4d8c8, 0x1a1a1a, 0xf0c0a0, 0xc8a0e0)[q % 5]
            if q % 3 == 0: cyl(f'cos{k}{q}', .02, .12, (x - .6 + q * .16, Y1 - .25, .86), mat(f'BS2_Cos{c:06x}', c, .3, .3), rt, 10)
            else: rbox(f'cos{k}{q}', (.06, .04, .04), (x - .6 + q * .16, Y1 - .2, .825), mat(f'BS2_Cos{c:06x}', c, .3, .3), rt, .01)
        lathe(f'spray{k}', [(0, 0), (.03, 0), (.03, .2), (.01, .24), (0, .24)], (x + .55, Y1 - .3, .805), mat('BS2_Spray', 0x2a2a2e, .5, .3), rt, 12)
    # costume rack
    cr = node('costumes', rt, (X0 + .5, .3, 0), (0, 0, PI / 2))
    for sx in (-1, 1): stick(f'cr_post{sx}', (sx * .9, 0, 0), (sx * .9, 0, 1.7), .02, M_chrome(), cr, 6)
    stick('cr_bar', (-.9, 0, 1.7), (.9, 0, 1.7), .02, M_chrome(), cr, 6)
    for q in range(7):
        c = (0xd8b040, 0xe8e8f0, 0x1a1a1a, 0xc82a4a, 0x3a6ad8, 0xd8b040, 0xe8e8f0)[q]
        rbox(f'cr_jacket{q}', (.06, .5, .8), (-.75 + q * .25, 0, 1.25), mat(f'BS2_Sequin{c:06x}', c, .8, .25, coat=.5), cr, .04)
    # sofa + snack table + water
    sf = node('sofa', rt, (1.6, -1.6, 0))
    lm_ = mat('BS2_Sofa', 0x3a3a44, 0, .5, coat=.2)
    rbox('sf_seat', (2.0, .8, .4), (0, 0, .25), lm_, sf, .06); rbox('sf_back', (2.0, .22, .5), (0, -.35, .65), lm_, sf, .06)
    box('snack_table', (1.2, .6, .04), (1.6, -.6, .45), mat('BS2_Table', 0xf4f4f0, 0, .3), rt)
    for sx in (-1, 1): box(f'st_leg{sx}', (.04, .55, .42), (1.6 + sx * .55, -.6, .22), M_chrome(), rt)
    for q in range(6): lathe(f'water{q}', [(0, 0), (.03, 0), (.03, .18), (.012, .22), (0, .22)], (1.15 + q * .17, -.5, .47), mat('BS2_Bottle', 0xd8ecf8, 0, .05, transm=.8, alpha=.5), rt, 10)
    for q in range(3): rbox(f'snack{q}', (.18, .1, .25), (1.3 + q * .3, -.75, .595), mat(f'BS2_Snack{q}', (0xf0a020, 0xd82a2a, 0x2a8ad0)[q], 0, .5), rt, .02)
    # monitor with stage feed
    def stage_feed(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(10, 6, 20))
        for k in range(6): d.polygon([(W * (k + .5) / 6, 0), (W * (k + .2) / 6 - 60, H_), (W * (k + .8) / 6 + 60, H_)], fill=(80, 30, 120))
        d.rectangle([0, H_ * .78, W, H_], fill=(30, 20, 40))
        for k in range(5): d.ellipse([W * (k + .5) / 5 - 18, H_ * .5, W * (k + .5) / 5 + 18, H_ * .78], fill=(240, 230, 250))
        d.text((20, 20), 'LIVE  KURO STAGE  CAM 2', fill=(255, 60, 60))
    mn = node('monitor', rt, (X1 - .07, .2, 1.6), (0, 0, -PI / 2))
    rbox('mn_body', (1.0, .05, .6), (0, 0, 0), M_blackgloss(), mn, .01)
    feed = plane_uv('mn_screen', .95, .54, (0, -.027, 0), mat('BS2_Feed', 0xffffff, 0, .2, tex=_tex('bs2_feed.jpg', (960, 540), stage_feed), emit_tex=True, emit_s=2.5), mn)
    # mics + in-ears table
    mt = node('mic_table', rt, (-1.3, -1.6, 0))
    box('mt_top', (1.0, .5, .04), (0, 0, .75), mat('BS2_Table', 0xf4f4f0, 0, .3), mt)
    for sx in (-1, 1): box(f'mt_leg{sx}', (.04, .45, .73), (sx * .45, 0, .37), M_chrome(), mt)
    for q in range(5):
        stick(f'mic{q}', (-.35 + q * .17, -.1, .78), (-.35 + q * .17, .1, .78), .018, M_blackmatte(), mt, 10)
        sphere(f'mic_head{q}', .03, (-.35 + q * .17, -.13, .78), M_chrome(), mt, 10, 8)
        rbox(f'pack{q}', (.07, .03, .1), (-.35 + q * .17, .15, .81), M_blackmatte(), mt, .01)
    sign('bs2_door', ['KURO', '대기실'], .6, .4, (3.1, Y0 + .07, 1.5), (20, 20, 24), (255, 255, 255), rt, rot=(0, 0, PI), res=(400, 270), emit=.4)
    oa = node('onair', rt)
    box('oa_box', (.6, .08, .2), (3.1, Y0 + .1, 2.4), M_blackmatte(), rt)
    sign('bs2_onair_dim', ['ON AIR'], .55, .16, (3.1, Y0 + .145, 2.4), (60, 20, 20), (120, 60, 60), rt, rot=(0, 0, PI), res=(500, 145), emit=0)
    sign('bs2_onair_lit', ['ON AIR'], .55, .16, (3.1, Y0 + .15, 2.4), (230, 20, 30), (255, 255, 255), oa, rot=(0, 0, PI), res=(500, 145), emit=8)
    oa.scale = OFF
    for k in range(4): box(f'locker{k}', (.5, .5, 1.8), (X1 - .3, -2.1 + k * .52 + 2.4 if k > 9 else -1.0 - k * 0 + k * .52 - 1.0, .9), mat('BS2_Locker', 0x6a6a74, .4, .4), rt) if False else None
    lights = node('lights', rt)
    for x in (-2, 0, 2): box(f'ceil_panel{x}', (.8, .8, .02), (x, 0, H - .01), glow('BS2_Panel', 0xfff4f0, 8), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(bulbs, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(oa, 'onair', 'scale', [(0, OFF), (.8, OFF), (.85, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(feed, 'monitor', 'scale', [(t, (1, 1, 1) if random.Random(int(t * 10)).random() > .12 else (1, 1, .001)) for t in [i * .1 for i in range(41)]])
    return rt

for f in (botanical, backstage): f.keep_origin = True
ASSETS = {'ka_set_botanical': botanical, 'ka_set_backstage': backstage}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
