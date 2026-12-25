"""Walk-in outdoor sets: bus-stop street and apartment playground.
ka_set_busstop_street: a 60 m stretch of a Korean city street: four-lane road with lane lines, a bus-only lane in blue, a zebra
  crossing, kerbs and a paved sidewalk with tree grates and zelkova trees, a glass bus shelter with bench, route map and a lit
  arrival board, a bus-stop pole, street lamps, bollards, a pedestrian signal and a traffic light, a four-storey shop strip with
  signs behind, a city bus and a taxi.  Clips: 'arrive' (bus pulls in and opens), 'drive' (taxi passes, wheels spin),
  'illuminate' (lamps and signs on).
ka_set_playground: apartment playground: rubber safety surface, a combination play tower with two decks, roofs, a tube slide and
  a straight slide, a rope bridge, a climbing wall, a two-seat swing, a see-saw, two spring riders, a sandbox, benches, a fence,
  zelkova trees and two apartment slabs behind.  Clips: 'play' (swings, see-saw and spring riders move), 'illuminate'.
All names fictional (KURO).  run: python3 a_set_street_play.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd2 import sculpt, E
import a_yd_kit as K
import a_props_hd43 as V

PI = math.pi
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OFF = (.001, .001, .001)

def glow(name, col, s=8): return mat(name, col, 0, .2, emit=col, emit_s=s)
def sign_tex(text, bg, fg, size=(900, 200), fs=100, font=FK):
    return lambda im, d: (d.rectangle([0, 0, size[0], size[1]], fill=bg), d.text((size[0] / 2, size[1] / 2), text, font=ImageFont.truetype(font, fs), fill=fg, anchor='mm'))
def M_asphalt(): return mat('SP_Asphalt', 0x3a3a3c, 0, .85, tex='asphalt_col.jpg', ntex='asphalt_nrm.jpg', nstr=.8)
def M_paint(col=0xf4f4f0): return mat(f'SP_Paint{col:06x}', col, 0, .6)
def M_pave(): return mat('SP_Pave', 0xc8c0b4, 0, .8, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=.6)
def M_curb(): return mat('SP_Curb', 0xb8b6b0, 0, .7, tex='concrete_col.jpg')
def M_pole(): return mat('SP_Pole', 0x4a4e52, .6, .4)

def street_lamp(name, parent, loc, rz, lamps):
    g = node(name, parent, loc, (0, 0, rz))
    stick(f'{name}_post', (0, 0, 0), (0, 0, 8.0), .09, M_pole(), g, 12)
    tube(f'{name}_arm', [(0, 0, 7.6), (0, -.8, 8.2), (0, -2.0, 8.3)], .05, M_pole(), g, 8)
    rbox(f'{name}_head', (.35, .7, .12), (0, -2.1, 8.25), M_pole(), g, .03)
    lit = node(f'{name}_lit', g)
    box(f'{name}_lens', (.3, .6, .02), (0, -2.1, 8.18), glow('SP_LampLens', 0xfff0d0, 20), lit)
    lamps.append(lit)
    return g

def bus_shelter(name, parent, loc, signs):
    g = node(name, parent, loc)
    for x in (-2.0, 2.0):
        for y in (-.1, 1.3): stick(f'{name}_post{x}{y}', (x, y, 0), (x, y, 2.6), .05, M_pole(), g, 10)
    rbox(f'{name}_roof', (4.4, 1.9, .12), (0, .55, 2.66), mat('SP_ShelterRoof', 0x2a2e32, .4, .4), g, .02)
    box(f'{name}_roof_glass', (4.0, 1.5, .02), (0, .55, 2.73), mat('SP_RoofGlass', 0xa8c8d8, 0, .05, transm=.6, alpha=.4), g)
    box(f'{name}_back_glass', (3.95, .02, 2.2), (0, 1.3, 1.3), mat('SP_ShelterGlass', 0xd8e8f0, 0, .03, transm=.85, alpha=.25), g)
    for s in (-1, 1): box(f'{name}_side_glass{s}', (.02, 1.3, 2.2), (s * 2.0, .6, 1.3), mat('SP_ShelterGlass', 0xd8e8f0, 0, .03, transm=.85, alpha=.25), g)
    rbox(f'{name}_bench', (2.6, .45, .05), (-.3, 1.0, .46), mat('SP_BenchWood', 0xffffff, 0, .5, tex='wood_pine_col.jpg'), g, .01)
    for x in (-1.4, .8): box(f'{name}_bench_leg{x}', (.06, .4, .44), (x, 1.0, .22), M_pole(), g)
    plane_uv(f'{name}_map', 1.1, 1.5, (1.4, 1.285, 1.4), mat('SP_RouteMap', 0xffffff, 0, .4, tex=_tex('sp_map.jpg', (440, 600), lambda im, d: (d.rectangle([0, 0, 440, 600], fill=(250, 250, 246)), d.rectangle([0, 0, 440, 70], fill=(30, 90, 200)), d.text((220, 35), 'KURO 버스 노선', font=ImageFont.truetype(FK, 34), fill=(255, 255, 255), anchor='mm'), [d.line([(40, 110 + i * 90), (400, 140 + i * 70)], fill=c, width=8) for i, c in enumerate(((30, 90, 200), (60, 180, 60), (230, 60, 40), (240, 180, 30), (140, 60, 180)))] and None, [d.ellipse([60 + i * 60, 470, 80 + i * 60, 490], fill=(30, 30, 30)) for i in range(6)] and None)), emit_tex=True, emit=0xffffff, emit_s=.6), g)
    bis = node(f'{name}_bis', g)
    rbox(f'{name}_bis_box', (1.4, .12, .42), (-1.2, .2, 2.35), M_blackgloss(), bis, .01)
    plane_uv(f'{name}_bis_scr', 1.32, .34, (-1.2, .138, 2.35), mat('SP_BIS', 0xffffff, 0, .2, tex=_tex('sp_bis.jpg', (660, 170), lambda im, d: (d.rectangle([0, 0, 660, 170], fill=(5, 5, 8)), d.text((20, 40), '470  KURO역', font=ImageFont.truetype(FK, 40), fill=(255, 170, 40), anchor='lm'), d.text((640, 40), '곧 도착', font=ImageFont.truetype(FK, 40), fill=(255, 80, 60), anchor='rm'), d.text((20, 120), '6211  시청앞', font=ImageFont.truetype(FK, 40), fill=(80, 220, 120), anchor='lm'), d.text((640, 120), '5분', font=ImageFont.truetype(FK, 40), fill=(80, 220, 120), anchor='rm'))), emit_tex=True, emit=0xffffff, emit_s=2.0), bis, rot=(0, 0, PI))
    signs.append(bis)
    stick(f'{name}_stop_pole', (2.6, -.2, 0), (2.6, -.2, 3.0), .04, M_pole(), g, 10)
    plane_uv(f'{name}_stop_sign', .5, .7, (2.6, -.23, 2.6), mat('SP_StopSign', 0xffffff, 0, .4, tex=_tex('sp_stop.jpg', (250, 350), lambda im, d: (d.rectangle([0, 0, 250, 350], fill=(30, 90, 200)), d.ellipse([50, 30, 200, 180], fill=(255, 255, 255)), d.text((125, 105), 'BUS', font=ImageFont.truetype(FB, 44), fill=(30, 90, 200), anchor='mm'), d.text((125, 250), 'KURO역', font=ImageFont.truetype(FK, 44), fill=(255, 255, 255), anchor='mm'), d.text((125, 310), '12-345', font=ImageFont.truetype(FB, 30), fill=(255, 255, 255), anchor='mm')))), g)
    return g

def busstop_street(rt):
    K.reset_protos(); K.BLDG = None
    L = 60.0
    box('road', (L, 14, .1), (0, -7, -.05), M_asphalt(), rt)
    box('bus_lane', (L, 3.2, .002), (0, -1.9, .001), mat('SP_BusLane', 0x2a4a9a, 0, .7), rt)
    for y, col in ((-3.5, 0xf4f4f0), (-10.5, 0xf4f4f0)):
        for k in range(20): box(f'lane{y}_{k}', (3.0, .15, .003), (-L / 2 + 1.5 + k * 3.0, y, .002), M_paint(col), rt) if k % 2 == 0 else None
    for dy in (-.12, .12): box(f'centre{dy}', (L, .14, .003), (0, -7 + dy, .002), M_paint(0xf0c020), rt)
    for k in range(13): box(f'zebra{k}', (4.0, .5, .004), (14, -.6 - k * 1.0, .003), M_paint(), rt)
    box('curb', (L, .25, .18), (0, .125, .09), M_curb(), rt)
    box('sidewalk', (L, 4.2, .16), (0, 2.35, .08), M_pave(), rt)
    for k in range(int(L / 1.2)): box(f'pave_joint{k}', (.01, 4.2, .002), (-L / 2 + k * 1.2, 2.35, .161), mat('SP_Joint', 0x8a8680, 0, .9), rt)
    box('tactile', (L, .3, .005), (0, .55, .163), mat('SP_Tactile', 0xf0c020, 0, .6), rt)
    signs = []; lamps = []
    bus_shelter('shelter', rt, (-2, 1.2, .16), signs)
    for k, x in enumerate((-22, -8, 6, 22)):
        box(f'grate{k}', (1.2, 1.2, .01), (x, 1.2, .165), mat('SP_Grate', 0x3a3a3c, .6, .5), rt)
        K.tree_real(rt, (x, 1.2, .16), k * 1.3, 'zelkova', .75)
    for k, x in enumerate((-28, -13, 2, 17)): street_lamp(f'lamp{k}', rt, (x, .5, .16), 0, lamps)
    for k in range(5): lathe(f'bollard{k}', [(0, 0), (.09, 0), (.09, .7), (.06, .8), (0, .8)], (10.0 + k * .9, .5, .16), M_pole(), rt, 16)
    # pedestrian signal + traffic light
    stick('ped_pole', (16.8, .5, .16), (16.8, .5, 3.0), .06, M_pole(), rt, 10)
    rbox('ped_box', (.35, .25, .7), (16.8, .35, 2.6), M_blackmatte(), rt, .03)
    ped = node('ped_lit', rt)
    box('ped_green', (.26, .02, .26), (16.8, .22, 2.4), glow('SP_PedGreen', 0x30ff70, 10), ped)
    stick('tl_pole', (17.5, .5, .16), (17.5, .5, 6.0), .1, M_pole(), rt, 12)
    stick('tl_arm', (17.5, .5, 5.8), (17.5, -9.0, 5.8), .07, M_pole(), rt, 10)
    rbox('tl_box', (.3, 1.3, .35), (17.5, -6.0, 5.6), M_blackmatte(), rt, .03)
    for k, col in enumerate((0xff2a1a, 0xffb020, 0x30ff70)): cyl(f'tl_lamp{k}', .12, .03, (17.34, -6.4 + k * .4, 5.6), glow(f'SP_TL{k}', col, 10 if k == 0 else .3), rt, 16, rot=(0, PI / 2, 0))
    # shops behind
    K.lowrise(rt, 'shops', K.rect(0, 11.6, 54, 14), 4, 'stone_grey', random.Random('st1'))
    # vehicles
    bus = node('bus', rt, (-3.0, -1.9, 0), (0, 0, -PI / 2))
    V.hd_city_bus(bus)
    taxi = node('taxi', rt, (-25, -8.8, 0), (0, 0, PI / 2))
    V.hd_taxi(taxi)
    D_ = 4.0
    clip(bus, 'arrive', 'location', [(0, (-34.0, -1.9, 0)), (2.8, (-4.0, -1.9, 0)), (3.2, (-3.0, -1.9, 0)), (D_, (-3.0, -1.9, 0))])
    clip(taxi, 'drive', 'location', [(0, (-30, -8.8, 0)), (D_, (30, -8.8, 0))], linear=True)
    for n in lamps + signs + [ped]:
        clip(n, 'illuminate', 'scale', [(0, OFF), (.5, OFF), (.55, (1, 1, 1)), (D_, (1, 1, 1))])

# ================================================================ playground
def M_play(col): return mat(f'SP_Play{col:06x}', col, 0, .4, coat=.4)

def playground(rt):
    K.reset_protos(); K.BLDG = None
    box('lawn', (80, 70, .1), (0, 0, -.05), mat('SP_Lawn', 0xffffff, 0, .9, tex='grass_col.jpg'), rt)
    box('surface', (18, 14, .06), (0, 0, .03), mat('SP_Rubber', 0x3a8a6a, 0, .9, ntex='concrete_nrm.jpg', nstr=.5), rt)
    for k, (x, y, r) in enumerate(((-4, 2, 1.2), (3, -3, 1.0), (5, 3.5, .9))):
        cyl(f'surf_dot{k}', r, .005, (x, y, .061), mat(f'SP_Dot{k}', [0xe8c040, 0x4a8ad8, 0xe86a4a][k], 0, .9), rt, 32)
    for s in (-1, 1):
        box(f'edge_x{s}', (18.4, .2, .25), (0, s * 7.1, .125), M_curb(), rt)
        box(f'edge_y{s}', (.2, 14.2, .25), (s * 9.1, 0, .125), M_curb(), rt)
    # play tower
    tw = node('tower', rt, (-3.5, 1.5, 0))
    for (x, y, h, col) in ((-1.2, -1.2, 1.5, 0xe84a3a), (1.2, -1.2, 1.5, 0xe84a3a), (-1.2, 1.2, 1.5, 0xe84a3a), (1.2, 1.2, 1.5, 0xe84a3a)):
        stick(f'tw_post{x}{y}', (x, y, 0), (x, y, 3.4), .07, M_play(0xe84a3a), tw, 12)
    rbox('tw_deck', (2.5, 2.5, .08), (0, 0, 1.5), M_play(0xf0c030), tw, .02)
    for s in (-1, 1): rbox(f'tw_panel{s}', (2.4, .05, .8), (0, s * 1.22, 1.95), M_play(0x3a7ad8), tw, .02)
    lathe('tw_roof', [(0, 1.2), (1.85, 0), (1.85, -.06), (0, 1.14)], (0, 0, 3.4), M_play(0x3a7ad8), tw, 4).rotation_euler = (0, 0, PI / 4)
    # tube slide spiralling down from the deck
    pts = [(1.25 + 0.0, .3, 1.55)]
    for i in range(1, 25):
        a = i / 24 * 1.4 * PI
        pts.append((1.25 + 1.3 * math.sin(a), .3 - 1.3 + 1.3 * math.cos(a), 1.55 - 1.4 * i / 24))
    tube('tube_slide', pts, .38, mat('SP_TubeSlide', 0xf0c030, 0, .3, coat=.6, double=True), tw, 20)
    # straight slide off the other side
    sl = node('slide', tw, (-1.25, 0, 1.5))
    rbox('slide_bed', (2.6, .6, .04), (-1.2, 0, -.7), M_play(0x4ab84a), sl, .02, rot=(0, .55, 0))
    for s in (-1, 1): rbox(f'slide_side{s}', (2.6, .05, .18), (-1.2, s * .3, -.62), M_play(0x4ab84a), sl, .02, rot=(0, .55, 0))
    # rope bridge to second deck
    tw2 = node('tower2', rt, (2.5, 1.5, 0))
    for x in (-.8, .8):
        for y in (-.8, .8): stick(f'tw2_post{x}{y}', (x, y, 0), (x, y, 2.6), .07, M_play(0xe84a3a), tw2, 12)
    rbox('tw2_deck', (1.7, 1.7, .08), (0, 0, 1.2), M_play(0xf0c030), tw2, .02)
    lathe('tw2_roof', [(0, .9), (1.3, 0), (1.3, -.06), (0, .84)], (0, 0, 2.6), M_play(0xe84a3a), tw2, 4).rotation_euler = (0, 0, PI / 4)
    for k in range(12):
        t = k / 11; x = -2.25 + t * 3.9
        z = 1.54 - .3 * t - .15 * math.sin(PI * t)
        rbox(f'bridge_plank{k}', (.22, .7, .04), (x, 1.5, z), M_play(0xd8a860), rt, .01)
    for s in (-1, 1):
        rp = [(-2.25 + t * 3.9, 1.5 + s * .38, 1.54 - .3 * t - .15 * math.sin(PI * t) + .7) for t in [i / 10 for i in range(11)]]
        tube(f'bridge_rope{s}', rp, .02, mat('SP_Rope', 0x2a4a8a, 0, .7), rt, 6)
    cw = node('climb_wall', tw2, (0, -.85, 0))
    rbox('cw_panel', (1.6, .08, 1.3), (0, 0, .62), M_play(0x8a5ad8), cw, .02, rot=(.3, 0, 0))
    for k in range(9): sphere(f'cw_hold{k}', .05, (-.55 + (k % 3) * .55, -.12 - (k // 3) * .1, .25 + (k // 3) * .38), M_play([0xf0c030, 0xe84a3a, 0x4ab84a][k % 3]), cw, 8, 6, (1, .6, 1))
    # swings
    sw = node('swing_frame', rt, (-2.5, -4.2, 0))
    for s in (-1, 1):
        stick(f'sw_a{s}a', (s * 1.8, -.8, 0), (s * 1.8, 0, 2.5), .06, M_play(0x3a7ad8), sw, 10)
        stick(f'sw_a{s}b', (s * 1.8, .8, 0), (s * 1.8, 0, 2.5), .06, M_play(0x3a7ad8), sw, 10)
    stick('sw_top', (-1.9, 0, 2.5), (1.9, 0, 2.5), .07, M_play(0x3a7ad8), sw, 10)
    swings = []
    for k, x in enumerate((-.8, .8)):
        p = node(f'swing{k}', sw, (x, 0, 2.48))
        for s in (-1, 1): stick(f'sw_chain{k}{s}', (s * .22, 0, 0), (s * .22, 0, -1.95), .008, M_chrome(), p, 6)
        rbox(f'sw_seat{k}', (.5, .2, .04), (0, 0, -1.97), M_blackmatte(), p, .015)
        swings.append(p)
    # see-saw
    ss = node('seesaw', rt, (4.5, -3.8, 0))
    rbox('ss_base', (.3, .5, .45), (0, 0, .225), M_play(0xe84a3a), ss, .03)
    beam = node('ss_beam', ss, (0, 0, .5))
    rbox('ss_plank', (3.2, .3, .06), (0, 0, 0), M_play(0xf0c030), beam, .02)
    for s in (-1, 1):
        rbox(f'ss_seat{s}', (.35, .32, .05), (s * 1.4, 0, .05), M_play(0x3a7ad8), beam, .02)
        stick(f'ss_handle{s}', (s * 1.15, -.12, .03), (s * 1.15, -.12, .35), .015, M_chrome(), beam, 6)
        stick(f'ss_handle2{s}', (s * 1.15, .12, .03), (s * 1.15, .12, .35), .015, M_chrome(), beam, 6)
    # spring riders
    riders = []
    for k, (x, y, col) in enumerate(((6.5, 1.0, 0xf0c030), (6.5, 3.5, 0xe86a4a))):
        rr = node(f'rider{k}', rt, (x, y, .06))
        for j in range(8): torus(f'rider_spring{k}{j}', .1, .02, (0, 0, .05 + j * .05), M_chrome(), rr, 16, 6)
        body = node(f'rider_body{k}', rr, (0, 0, .45))
        sculpt(f'rider_m{k}', [E((0, 0, .15), 1, (.18, .45, .18)), E((0, -.4, .38), 1, (.14, .14, .16))], body, M_play(col), res=.02)
        stick(f'rider_bar{k}', (-.15, -.25, .4), (.15, -.25, .4), .015, M_chrome(), body, 6)
        riders.append(body)
    # sandbox, benches, fence
    for s_ in (-1, 1):
        box(f'sand_rim_x{s_}', (3.2, .15, .3), (5.0, -.5 + s_ * 1.525, .15), M_play(0xd8a860), rt)
        box(f'sand_rim_y{s_}', (.15, 3.2, .3), (5.0 + s_ * 1.525, -.5, .15), M_play(0xd8a860), rt)
    box('sand', (3.0, 3.0, .28), (5.0, -.5, .15), mat('SP_Sand', 0xe8d4a0, 0, .95, ntex='concrete_nrm.jpg', nstr=1.2), rt)
    lathe('sand_bucket', [(0, 0), (.1, 0), (.12, .15), (0, .02)], (4.6, -.2, .3), M_play(0x3a7ad8), rt, 16, close_top=False)
    for k, (x, y, rz) in enumerate(((-7.5, -5.5, 0), (-7.5, 5.5, PI), (7.8, -6.0, 0))):
        g = node(f'bench{k}', rt, (x, y, .06), (0, 0, rz))
        for j in range(4): rbox(f'bench_slat{k}{j}', (1.6, .1, .04), (0, -.15 + j * .11, .45), mat('SP_BenchWood', 0xffffff, 0, .5, tex='wood_pine_col.jpg'), g, .01)
        for j in range(3): rbox(f'bench_back{k}{j}', (1.6, .04, .09), (0, .3, .6 + j * .12), mat('SP_BenchWood', 0xffffff, 0, .5, tex='wood_pine_col.jpg'), g, .01, rot=(-.15, 0, 0))
        for sx in (-1, 1): box(f'bench_leg{k}{sx}', (.06, .5, .45), (sx * .7, .05, .22), M_pole(), g)
    for k in range(37):
        x = -9.0 + k * .5
        for s in (-1, 1): stick(f'fence_y{s}{k}', (x, s * 7.5, 0), (x, s * 7.5, .9), .015, mat('SP_Fence', 0x3a6a3a, .3, .5), rt, 6)
    for s in (-1, 1):
        stick(f'fence_rail_y{s}', (-9.0, s * 7.5, .85), (9.0, s * 7.5, .85), .02, mat('SP_Fence', 0x3a6a3a, .3, .5), rt, 6)
    plane_uv('play_sign', 1.4, .5, (-8.5, -7.45, 1.4), mat('SP_PlaySign', 0xffffff, 0, .5, tex=_tex('sp_play.jpg', (700, 250), sign_tex('KURO 어린이 놀이터', (40, 140, 80), (255, 255, 255), (700, 250), 64))), rt)
    stick('play_sign_post', (-8.5, -7.48, 0), (-8.5, -7.48, 1.15), .03, M_pole(), rt, 8)
    for k, (x, y) in enumerate(((-11, 0), (11, -2), (11, 5), (-11, 6))): K.tree_real(rt, (x, y, 0), k * 1.7, 'zelkova', .8)
    for i, (y, fl) in enumerate(((22, 15), (-24, 12))):
        K.apartment(rt, f'apt{i}', 0, y, 0, 46.0, fl, rnd=random.Random(f'pg{i}'), dong=str(105 + i), brand='KURO PARK', front=['apt_white', 'apt_cream'][i])
    lamps = []
    for k, (x, y) in enumerate(((-9.6, -7.6), (9.6, 7.6))):
        stick(f'plamp_post{k}', (x, y, 0), (x, y, 4.0), .06, M_pole(), rt, 10)
        lit = node(f'plamp_lit{k}', rt); sphere(f'plamp_globe{k}', .22, (x, y, 4.15), glow('SP_Globe', 0xfff0d0, 12), lit, 16, 10); lamps.append(lit)
    D_ = 4.0
    for k, p in enumerate(swings):
        a = .7 if k == 0 else .45
        clip(p, 'play', 'rotation_euler', [(t, (a * math.sin(t * 2 * PI / 2.0 + k), 0, 0)) for t in [i * .125 for i in range(33)]])
    clip(beam, 'play', 'rotation_euler', [(t, (0, .22 * math.sin(t * 2 * PI / 2.0), 0)) for t in [i * .25 for i in range(17)]])
    for k, b in enumerate(riders):
        clip(b, 'play', 'rotation_euler', [(t, (.18 * math.sin(t * 2 * PI / 1.0 + k), .08 * math.sin(t * 2 * PI / 1.3), 0)) for t in [i * .125 for i in range(33)]])
    for n in lamps: clip(n, 'illuminate', 'scale', [(0, OFF), (.5, OFF), (.55, (1, 1, 1)), (D_, (1, 1, 1))])

busstop_street.keep_origin = True
playground.keep_origin = True
ASSETS = {'ka_set_busstop_street': busstop_street, 'ka_set_playground': playground}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
