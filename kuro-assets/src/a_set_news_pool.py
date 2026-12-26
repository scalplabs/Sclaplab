"""Walk-in sets: TV news studio and a hotel indoor pool.
ka_set_news_studio: KURO NEWS studio (about 14 x 10 m): a curved anchor desk with logo panel, two anchor chairs, a wide
  curved LED wall showing the city and a headline, a standing presenter screen, three studio cameras on pedestals with
  teleprompters, floor monitors, a lighting grid with fresnels and softboxes, cables, a glass control-room window with
  monitors and an ON AIR sign.  Clips: 'illuminate', 'onair' (ON AIR sign lights, LED wall changes to a breaking-news
  card), 'cameras' (camera pedestals dolly).
ka_set_indoor_pool: hotel indoor pool (about 20 x 12 m): a tiled pool with clear water and lane lines, steps and chrome
  ladders, a round jacuzzi, white loungers with towels and side tables, potted palms, a glass wall to a night skyline,
  a timber ceiling with light coves and underwater lights.  Clips: 'illuminate', 'underwater' (pool lights fade up),
  'ripple' (water surface undulates).
All names fictional (KURO).  run: python3 a_set_news_pool.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont, Image
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, exec_chair, tile_tex
from a_set_river_alley import skyline_png

PI = math.pi
OFF = (.001, .001, .001)
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def led_tex(v):
    def fn(im, d):
        W, H_ = im.size
        if v == 0:
            for y in range(H_): t = y / H_; d.line([(0, y), (W, y)], fill=(int(10 + 30 * t), int(30 + 60 * t), int(80 + 100 * t)))
            r = random.Random(5)
            for q in range(70):
                x = r.randint(0, W); w = r.randint(20, 70); h = r.randint(60, int(H_ * .7))
                d.rectangle([x, H_ - h, x + w, H_], fill=(14, 22, 44))
                for yy in range(H_ - h + 8, H_, 14):
                    for xx in range(x + 4, x + w - 4, 10):
                        if r.random() < .5: d.rectangle([xx, yy, xx + 4, yy + 6], fill=(255, 220, 140))
            d.text((90, 90), 'KURO NEWS', font=ImageFont.truetype(FB, 110), fill=(255, 255, 255))
        else:
            d.rectangle([0, 0, W, H_], fill=(160, 14, 20))
            d.rectangle([0, H_ * .62, W, H_ * .82], fill=(255, 255, 255))
            d.text((W / 2, H_ * .3), '속보', font=ImageFont.truetype(FK, 220), fill=(255, 255, 255), anchor='mm')
            d.text((W / 2, H_ * .72), 'KURO 그룹 회장 긴급 기자회견', font=ImageFont.truetype(FK, 90), fill=(160, 14, 20), anchor='mm')
    return fn

def studio_camera(name, parent, loc, rz):
    g = node(name, parent, loc, (0, 0, rz))
    for k in range(3):
        a = k * 2 * PI / 3; stick(f'{name}_leg{k}', (0, 0, .2), (math.cos(a) * .45, math.sin(a) * .45, .06), .025, M_blackmatte(), g, 8)
        sphere(f'{name}_wheel{k}', .05, (math.cos(a) * .45, math.sin(a) * .45, .05), M_blackmatte(), g, 10, 8)
    cyl(f'{name}_column', .08, 1.0, (0, 0, .2), M_satin(), g, 16)
    cyl(f'{name}_ring', .3, .03, (0, 0, 1.05), M_satin(), g, 24)
    hd = node(f'{name}_head', g, (0, 0, 1.25))
    rbox(f'{name}_body', (.28, .55, .3), (0, 0, 0), mat('NS_CamBody', 0x2a2c30, .3, .4), hd, .02)
    cyl(f'{name}_lens', .09, .35, (0, -.28, 0), M_blackmatte(), hd, 20, rot=(PI / 2, 0, 0))
    rbox(f'{name}_prompter', (.45, .1, .36), (0, -.62, .02), M_blackmatte(), hd, .01)
    box(f'{name}_prompter_glass', (.42, .01, .32), (0, -.68, .02), mat('NS_Prompter', 0x88aacc, 0, .02, transm=.6, alpha=.4), hd, rot=(.6, 0, 0))
    box(f'{name}_tally', (.04, .02, .03), (0, -.1, .17), glow('NS_Tally', 0xff2020, 20), hd)
    rbox(f'{name}_vf', (.18, .12, .14), (0, .3, .12), M_blackmatte(), hd, .01)
    for s in (-1, 1): stick(f'{name}_handle{s}', (s * .12, .25, -.05), (s * .35, .65, -.1), .012, M_satin(), hd, 8)
    return g

def news_studio(rt):
    X0, X1, Y0, Y1, H = -7, 7, -5, 5, 5.0
    box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('NS_Floor', 0x1a1c20, 0, .25, coat=.6), rt)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('NS_Ceil', 0x0c0c0e, 0, .9), rt)
    wm = mat('NS_Wall', 0x1a1a1e, 0, .7)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(9.5, 13.0, 1.0, 2.6)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.2)
    # set platform
    plat = node('set', rt, (0, 1.5, 0))
    box('riser', (9, 5, .2), (0, 0, .1), mat('NS_Riser', 0x2a3a5a, .2, .3, coat=.5), plat)
    box('riser_led', (9, .02, .03), (0, -2.51, .18), glow('NS_RiserLED', 0x3a8aff, 8), plat)
    # curved LED wall (segments)
    lw = node('ledwall', plat, (0, 2.0, 0))
    segs = {0: [], 1: []}
    R, N = 7.0, 12
    for v in range(2):
        tx = _tex(f'ns_led{v}.jpg', (2400, 600), led_tex(v))
        m_ = mat(f'NS_Led{v}', 0xffffff, 0, .3, tex=tx, emit_tex=True, emit=0xffffff, emit_s=2.2)
        # build one curved strip mesh with UVs
        verts, faces, uvs = [], [], []
        for i in range(N + 1):
            a = -.6 + 1.2 * i / N
            for z in (.25, 3.6):
                verts.append((math.sin(a) * R, -math.cos(a) * R + R - .0 - v * .01, z))
        for i in range(N):
            faces.append((i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1))
        me = bpy.data.meshes.new(f'ledwall{v}'); me.from_pydata(verts, [], faces); me.update()
        uvl = me.uv_layers.new()
        for poly in me.polygons:
            for li in poly.loop_indices:
                vi = me.loops[li].vertex_index; i = vi // 2; uvl.data[li].uv = (i / N, vi % 2)
        o = bpy.data.objects.new(f'ledwall{v}', me); bpy.context.collection.objects.link(o); o.parent = lw; o.data.materials.append(m_)
        if v: o.scale = OFF
        segs[v].append(o)
    # anchor desk (curved)
    dk = node('desk', plat, (0, -.4, .2))
    torus('desk_top', 1.8, .06, (0, 1.6, .78), mat('NS_DeskTop', 0xffffff, 0, .1, tex='marble_white_col.jpg', coat=1), dk, 48, 8, arc=PI * .55, a0=PI * 1.225).scale = (1, 1, .4)
    torus('desk_front', 1.72, .04, (0, 1.6, .4), mat('NS_DeskFront', 0x1a2a4a, .3, .3, coat=.6), dk, 48, 8, arc=PI * .55, a0=PI * 1.225).scale = (1, 1, 9)
    torus('desk_led', 1.74, .01, (0, 1.6, .1), glow('NS_DeskLED', 0x3a8aff, 10), dk, 48, 6, arc=PI * .55, a0=PI * 1.225)
    sign('desk_logo', ['KURO NEWS'], 1.2, .3, (0, -.17, .45), (26, 42, 74), (255, 255, 255), dk, res=(900, 220), emit=1.2)
    for s in (-1, 1):
        exec_chair(f'anchor_chair{s}', dk, (s * .55, .55, 0), 0)
        rbox(f'laptop{s}', (.32, .22, .015), (s * .55, .05, .8), M_satin(), dk, .005)
        rbox(f'papers{s}', (.21, .3, .01), (s * .25, .0, .8), mat('NS_Paper', 0xf4f4f0, 0, .8), dk, .002)
        cyl(f'mic{s}', .008, .25, (s * .45, -.1, .8), M_blackmatte(), dk, 8)
    # presenter screen
    ps = node('presenter_screen', plat, (3.4, -.6, .2), (0, 0, -.5))
    rbox('ps_frame', (1.3, .08, 2.2), (0, 0, 1.3), M_blackgloss(), ps, .01)
    plane_uv('ps_screen', 1.2, 2.1, (0, -.045, 1.3), mat('NS_PS', 0xffffff, 0, .3, tex=_tex('ns_ps.jpg', (400, 700), lambda im, d: (d.rectangle([0, 0, 400, 700], fill=(20, 40, 90)), d.text((200, 100), '오늘의 날씨', font=ImageFont.truetype(FK, 50), fill=(255, 255, 255), anchor='mm'), d.text((200, 360), '-3°', font=ImageFont.truetype(FB, 160), fill=(255, 255, 255), anchor='mm'))), emit_tex=True, emit=0xffffff, emit_s=1.6), ps)
    # cameras
    cams = node('cameras', rt)
    cam_objs = []
    for k, (x, y, r) in enumerate(((-2.4, -2.2, -.35), (0, -2.6, 0), (2.4, -2.2, .35))):
        cam_objs.append(studio_camera(f'cam{k}', cams, (x, y, 0), r))
    # floor monitors
    for s in (-1, 1):
        fm = node(f'floor_mon{s}', rt, (s * 1.2, -.4, 0), (0, 0, PI + s * .3))
        rbox(f'fm{s}_case', (.6, .3, .4), (0, 0, .2), M_blackmatte(), fm, .02)
        box(f'fm{s}_scr', (.52, .01, .3), (0, -.16, .22), glow('NS_FloorMon', 0x9ab8e8, 1.5), fm, rot=(.4, 0, 0))
    # lighting grid
    grid = node('grid', rt)
    gm_ = mat('NS_Grid', 0x3a3a3e, .7, .4)
    for y in (-2.5, -.5, 1.5): stick(f'pipe_x{y}', (-6, y, H - .6), (6, y, H - .6), .025, gm_, grid, 8)
    for x in (-5, 0, 5): stick(f'pipe_y{x}', (x, -3.5, H - .6), (x, 3, H - .6), .025, gm_, grid, 8)
    for k in range(10):
        x = -4.8 + (k % 5) * 2.4; y = -2.5 if k < 5 else -.5
        fr = node(f'fresnel{k}', grid, (x, y, H - .75), (-.7, 0, 0))
        cyl(f'fres{k}_body', .14, .32, (0, 0, -.16), M_blackmatte(), fr, 16)
        cyl(f'fres{k}_lens', .12, .01, (0, 0, -.17), glow('NS_Fresnel', 0xfff0dc, 18), fr, 16)
    for s in (-1, 1):
        sb = node(f'softbox{s}', grid, (s * 2.5, 1.0, H - 1.2), (-.9, 0, 0))
        box(f'sb{s}_front', (1.4, .02, 1.0), (0, 0, 0), glow('NS_Softbox', 0xfaf8f4, 4), sb)
        box(f'sb{s}_back', (1.4, .3, 1.0), (0, .16, 0), M_blackmatte(), sb)
    # cables
    for k in range(3): stick(f'cable{k}', ((-2.4, 0, 2.4)[k], (-2.2, -2.6, -2.2)[k], .02), (X0 + 1 + k, Y0 + .5, .02), .012, M_blackmatte(), rt, 6)
    # control room window
    cr = node('control_room', rt, (4.5, Y0 - .1, 0))
    box('cr_glass', (3.4, .03, 1.6), (0, .02, 1.8), mat('NS_CrGlass', 0x2a3040, 0, .02, transm=.6, alpha=.5), cr)
    for q in range(5): box(f'cr_mon{q}', (.6, .02, .35), (-1.3 + q * .65, -.6, 1.55), glow('NS_CrMon', 0x8ab0e8, 1.2), cr)
    box('cr_room', (3.6, 1.6, 3.0), (0, -1.0, 1.5), mat('NS_CrRoom', 0x101014, 0, .9, double=True), cr)
    oa = sign('onair', ['ON AIR'], 1.0, .3, (4.5, Y0 + .11, 3.0), (60, 10, 10), (255, 255, 255), rt, rot=(0, 0, PI), res=(600, 180), emit=.2)
    oa_lit = sign('onair_lit', ['ON AIR'], 1.0, .3, (4.5, Y0 + .109, 3.0), (220, 20, 20), (255, 255, 255), rt, rot=(0, 0, PI), res=(600, 180), emit=6.0); oa_lit.scale = OFF
    lights = node('lights', rt)
    for i in range(3): box(f'work{i}', (1.0, .3, .03), (-4 + i * 4, -4, H - .02), glow('NS_Work', 0xfff4e8, 3), lights)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(oa_lit, 'onair', 'scale', [(0, OFF), (.8, OFF), (.81, (1, 1, 1)), (D_, (1, 1, 1))])
    for o in segs[0]: clip(o, 'onair', 'scale', [(0, (1, 1, 1)), (2.0, (1, 1, 1)), (2.01, OFF), (D_, OFF)])
    for o in segs[1]: clip(o, 'onair', 'scale', [(0, OFF), (2.0, OFF), (2.01, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, c in enumerate(cam_objs):
        p0 = tuple(c.location)
        clip(c, 'cameras', 'location', [(0, p0), (2.0, (p0[0] + (k - 1) * .6, p0[1] + .8, 0)), (4.0, p0)])
    return rt

def lounger(name, parent, loc, rz):
    g = node(name, parent, loc, (0, 0, rz)); wm_ = mat('IP_Lounger', 0xf4f4f0, 0, .4, coat=.3)
    rbox(f'{name}_bed', (.7, 1.6, .1), (0, -.15, .35), wm_, g, .03)
    rbox(f'{name}_back', (.7, .7, .1), (0, .82, .6), wm_, g, .03, rot=(-.8, 0, 0))
    for sx in (-1, 1):
        for sy in (-.8, .5): box(f'{name}_leg{sx}{sy}', (.05, .05, .3), (sx * .3, sy, .15), M_satin(), g)
    rbox(f'{name}_towel', (.6, .5, .03), (0, -.5, .42), mat('IP_Towel', 0x2a6a8a, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1.2), g, .01)
    return g

def indoor_pool(rt):
    X0, X1, Y0, Y1, H = -10, 10, -6, 6, 5.5
    tm = mat('IP_Tile', 0xffffff, 0, .3, tex=_tex('ip_tile_beige.jpg', (512, 512), tile_tex((224, 214, 196), (190, 180, 160), 6)), coat=.6)
    # pool basin 14 x 6 m, depth 1.4 m (cut into deck: draw walls + bottom; deck plane is replaced by four border pieces)
    pt = mat('IP_PoolTile', 0xffffff, 0, .25, tex=_tex('ip_tile_blue.jpg', (512, 512), tile_tex((40, 130, 190), (220, 230, 236), 8)), coat=.8)
    PX0, PX1, PY0, PY1, D = -7, 5, -2.5, 3.0, 1.4
    for nm, sz, lc in (('deck_s', (X1 - X0, PY0 - Y0, .1), (0, (Y0 + PY0) / 2, -.05)), ('deck_n', (X1 - X0, Y1 - PY1, .1), (0, (PY1 + Y1) / 2, -.05)),
                       ('deck_w', (PX0 - X0, PY1 - PY0, .1), ((X0 + PX0) / 2, (PY0 + PY1) / 2, -.05)), ('deck_e', (X1 - PX1, PY1 - PY0, .1), ((PX1 + X1) / 2, (PY0 + PY1) / 2, -.05))):
        uv_box(box(nm, sz, lc, tm, rt), .8)
    uv_box(box('pool_bottom', (PX1 - PX0, PY1 - PY0, .05), ((PX0 + PX1) / 2, (PY0 + PY1) / 2, -D), pt, rt), 1.0)
    for nm, sz, lc in (('pool_ws', (PX1 - PX0, .05, D), ((PX0 + PX1) / 2, PY0 - .025, -D / 2)), ('pool_wn', (PX1 - PX0, .05, D), ((PX0 + PX1) / 2, PY1 + .025, -D / 2)),
                       ('pool_ww', (.05, PY1 - PY0, D), (PX0 - .025, (PY0 + PY1) / 2, -D / 2)), ('pool_we', (.05, PY1 - PY0, D), (PX1 + .025, (PY0 + PY1) / 2, -D / 2))):
        uv_box(box(nm, sz, lc, pt, rt), 1.0)
    cm = mat('IP_Coping', 0xf4f2ec, 0, .3)
    for nm, sz, lc in (('cope_s', (PX1 - PX0 + .6, .3, .04), ((PX0 + PX1) / 2, PY0 - .15, .02)), ('cope_n', (PX1 - PX0 + .6, .3, .04), ((PX0 + PX1) / 2, PY1 + .15, .02)),
                       ('cope_w', (.3, PY1 - PY0, .04), (PX0 - .15, (PY0 + PY1) / 2, .02)), ('cope_e', (.3, PY1 - PY0, .04), (PX1 + .15, (PY0 + PY1) / 2, .02))):
        box(nm, sz, lc, cm, rt)
    # water: subdivided grid with a wave shape driven by an empty (ripple clip on a deform bone is heavy: use 2 grids swapped)
    wmat = mat('IP_Water', 0x8ad8f0, 0, .0, transm=1.0, alpha=.22, coat=1)
    waters = []
    for v in range(2):
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=28, size=1)
        w = bpy.context.active_object; w.name = f'water{v}'
        for p in w.data.vertices:
            x, y = p.co.x * (PX1 - PX0), p.co.y * (PY1 - PY0)
            p.co = (x, y, .012 * math.sin(x * 2.2 + v * PI) * math.cos(y * 1.7 + v * 1.3))
        w.location = ((PX0 + PX1) / 2, (PY0 + PY1) / 2, -.12); w.parent = rt; w.data.materials.append(wmat)
        for f_ in w.data.polygons: f_.use_smooth = True
        if v: w.scale = OFF
        waters.append(w)
    lanes = node('lanes', rt)
    for k in range(1, 5):
        y = PY0 + k * (PY1 - PY0) / 5
        for q in range(30): sphere(f'lane{k}_{q}', .05, (PX0 + .2 + q * .4, y, -.1), mat('IP_LaneR' if q % 2 else 'IP_LaneW', 0xd8342c if q % 2 else 0xf4f4f4, 0, .3), lanes, 8, 6)
    for q in range(4): box(f'step{q}', (1.6, .35, .2), (PX1 - .9, PY0 + .2 + q * .35, -.1 - q * .3), pt, rt)
    for k, y in enumerate((PY0 + 1.0, PY1 - 1.0)):
        ld = node(f'ladder{k}', rt, (PX0 + .1, y, 0))
        for s in (-.22, .22):
            stick(f'ld{k}_rail{s}', (0, s, -1.0), (0, s, .5), .02, M_chrome(), ld, 10); stick(f'ld{k}_top{s}', (0, s, .5), (-.35, s, .5), .02, M_chrome(), ld, 10); stick(f'ld{k}_down{s}', (-.35, s, .5), (-.35, s, .05), .02, M_chrome(), ld, 10)
        for q in range(3): box(f'ld{k}_tread{q}', (.08, .44, .03), (.02, 0, -.3 - q * .3), M_satin(), ld)
    # underwater lights
    uw = []
    for k in range(5):
        for y, rz in ((PY0 + .02, 0), (PY1 - .02, PI)):
            g = cyl(f'uw{k}{y}', .12, .02, (PX0 + 1.2 + k * 2.4, y, -.7), glow('IP_UW', 0x9ae8ff, 12), rt, 16, rot=(PI / 2, 0, 0)); g.scale = OFF; uw.append(g)
    # jacuzzi
    jc = node('jacuzzi', rt, (7.6, .2, .7))
    lathe('jac_rim', [(0, -.8), (1.3, -.8), (1.3, .1), (1.6, .1), (1.6, .14), (1.25, .14), (1.25, -.75), (0, -.75)], (0, 0, 0), cm, jc, 48)
    cyl('jac_water', 1.25, .01, (0, 0, -.05), mat('IP_JacWater', 0x8ad8f0, 0, .02, transm=1, alpha=.3, coat=1), jc, 48)
    for q in range(14): sphere(f'bubble{q}', .03, (math.cos(q) * .9 * ((q % 3) / 3 + .3), math.sin(q * 1.7) * .8 * ((q % 2) * .5 + .3), -.03), mat('IP_Bubble', 0xffffff, 0, .3, alpha=.5), jc, 8, 6)
    cyl('jac_glow', 1.2, .01, (0, 0, -.7), glow('IP_JacGlow', 0x7ad8ff, 3), jc, 48)
    # loungers along the north deck
    for k in range(6): lounger(f'lounger{k}', rt, (-7.2 + k * 2.1, PY1 + 1.6, 0), 0)
    for k in range(5):
        st = node(f'side_table{k}', rt, (-6.15 + k * 2.1, PY1 + 1.7, 0))
        cyl(f'st{k}_top', .2, .02, (0, 0, .45), M_walnut(), st, 20); cyl(f'st{k}_post', .02, .44, (0, 0, 0), M_satin(), st, 8)
        if k % 2 == 0: lathe(f'st{k}_glass', [(0, 0), (.03, 0), (.035, .14), (0, .14)], (0, 0, .47), mat('IP_Juice', 0xf0a030, 0, .05, transm=.5, alpha=.8, coat=1), st, 14)
    for q, (x, y) in enumerate(((X0 + .6, Y1 - .6), (X1 - .6, Y1 - .6), (X0 + .6, Y0 + .6), (X1 - .6, Y0 + .6))): plant(f'palm{q}', rt, (x, y, 0), 2.0)
    # walls: back wall solid, front (south) glass to skyline
    wm = mat('IP_Wall', 0xe8e0d4, 0, .6)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm, t=.2)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.2)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.2)
    box('glass_wall', (X1 - X0, .04, H), (0, Y0, H / 2), mat('IP_Glass', 0xd8e4ea, 0, .02, transm=.95, alpha=.1), rt)
    for k in range(11): box(f'mullion{k}', (.06, .1, H), (X0 + k * 2, Y0, H / 2), M_blackmatte(), rt)
    sky_png = os.path.join(TEX, 'ra_skyline.png'); skyline_png(sky_png)
    plane_uv('skyline', 80, 16, (0, Y0 - 30, 6), mat('IP_Skyline', 0xffffff, 0, 1, tex='ra_skyline.png', tex_alpha=True, emit_tex=True, emit=0xffffff, emit_s=1.0, double=True), rt, rot=(0, 0, PI))
    plane_uv('night_sky', 120, 50, (0, Y0 - 34, 20), mat('IP_NightSky', 0x0a1020, 0, 1, emit=0x101830, emit_s=1.0), rt, rot=(0, 0, PI))
    # timber ceiling with coves
    cl = mat('IP_Timber', 0xffffff, 0, .5, tex='wood_pine_col.jpg')
    for k in range(40): box(f'slat{k}', (.08, Y1 - Y0, .12), (X0 + .25 + k * .5, 0, H - .06), cl, rt)
    box('ceil_back', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .05), mat('IP_CeilBack', 0x1a1612, 0, .9), rt)
    lights = node('lights', rt)
    for k in range(2): box(f'cove{k}', (X1 - X0 - .4, .1, .05), (0, (-4.5, 4.5)[k], H - .2), glow('IP_Cove', 0xffe0b8, 8), lights)
    for i in range(6):
        for j in range(2): cyl(f'dl{i}{j}', .08, .01, (-7.5 + i * 3, -1 + j * 2.5, H - .14), glow('IP_DL', 0xfff0dc, 10), lights, 16)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, o in enumerate(uw):
        t0 = .5 + k * .1
        clip(o, 'underwater', 'scale', [(0, OFF), (t0, OFF), (t0 + .4, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(waters[0], 'ripple', 'scale', [(t, (1, 1, 1) if int(t * 2) % 2 == 0 else OFF) for t in (0, .49, .5, .99, 1.0, 1.49, 1.5, 1.99, 2.0, 2.49, 2.5, 2.99, 3.0, 3.49, 3.5, 4.0)])
    clip(waters[1], 'ripple', 'scale', [(t, OFF if int(t * 2) % 2 == 0 else (1, 1, 1)) for t in (0, .49, .5, .99, 1.0, 1.49, 1.5, 1.99, 2.0, 2.49, 2.5, 2.99, 3.0, 3.49, 3.5, 4.0)])
    return rt

for f in (news_studio, indoor_pool): f.keep_origin = True
ASSETS = {'ka_set_news_studio': news_studio, 'ka_set_indoor_pool': indoor_pool}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
