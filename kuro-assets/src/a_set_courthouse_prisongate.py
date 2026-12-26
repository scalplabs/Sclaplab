"""Sets: a courthouse front with the press waiting, and a prison's main gate on release day.
ka_set_courthouse_front: KURO지방법원 정문 (40 x 30 m): a wide flight of granite steps up to a colonnaded portico with
  bronze doors, the court name and a scales emblem, flag poles, a press pen behind barricades with tripod cameras,
  boom and stand microphones, police barricades and two black sedans at the kerb.  Clips: 'illuminate', 'flash'
  (camera flashes pop), 'flags' (the flags wave), 'doors' (the bronze doors open).
ka_set_prison_gate: KURO교도소 정문 (40 x 26 m): a high concrete perimeter wall with razor-wire coils, a watch tower
  with a searchlight, the steel main gate with a small pedestrian door, the institution's name plate, a guard booth,
  a waiting black van and a bench with a plate of tofu.  Clips: 'illuminate', 'gate' (the small door opens),
  'searchlight' (the tower light sweeps), 'wind' (the trees and flag move).
All names fictional.  run: python3 a_set_courthouse_prisongate.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_platform_board import sign, glow, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def sedan(name, parent, loc, rz):
    g = node(name, parent, loc, (0, 0, rz))
    rbox(f'{name}_body', (4.9, 1.9, .75), (0, 0, .6), mat('CH_Black', 0x0a0a0c, .5, .18, coat=1), g, .18)
    rbox(f'{name}_cab', (2.6, 1.7, .55), (-.3, 0, 1.22), mat('CH_Glass', 0x10141a, .3, .05, coat=1), g, .15)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'{name}_w{sx}{sy}', .34, .24, (sx * 1.6, sy * .85, .34), M_blackmatte(), g, 18, rot=(PI / 2, 0, 0))
        box(f'{name}_hl{sx}', (.04, .32, .1), (2.46, sx * .62, .72), mat('CH_HL', 0xf8f8f4, .2, .1), g)
    box(f'{name}_grille', (.03, .8, .2), (2.46, 0, .6), M_chrome(), g)
    return g

def camera_tripod(name, parent, loc, rz):
    g = node(name, parent, loc, (0, 0, rz))
    for k in range(3):
        a = k * 2 * PI / 3; stick(f'{name}_leg{k}', (0, 0, 1.4), (.4 * math.cos(a), .4 * math.sin(a), 0), .015, M_blackmatte(), g, 4)
    rbox(f'{name}_cam', (.5, .2, .25), (0, 0, 1.55), mat('CH_Cam', 0x2a2a2c, .3, .4), g, .03)
    cyl(f'{name}_lens', .07, .18, (0, -.1, 1.55), M_blackgloss(), g, 14, rot=(PI / 2, 0, 0))
    box(f'{name}_vf', (.12, .1, .08), (.2, .05, 1.72), M_blackmatte(), g)
    return g

def courthouse_front(rt):
    rr = random.Random(201)
    uv_box(box('ground', (60, 50, .04), (0, -5, -.03), mat('CH_Pave', 0xffffff, 0, .8, tex=_tex('ch_pave.jpg', (512, 512), tile_tex((176, 172, 166), (150, 146, 140), 4))), rt), 2.0)
    uv_box(box('road', (60, 8, .04), (0, -14, -.02), mat('CH_Road', 0xffffff, 0, .75, tex='asphalt_col.jpg'), rt), 4.0)
    granite = mat('CH_Granite', 0xffffff, 0, .55, tex=_tex('ch_granite2.jpg', (512, 512), tile_tex((168, 164, 156), (140, 136, 128), 2)))
    for k in range(10): uv_box(box(f'step{k}', (24, 1.6 - k * .0, .18), (0, -1.6 + k * .4, .09 + k * .18), granite, rt), 1.5)
    uv_box(box('podium', (28, 8, 1.8), (0, 6.0, .9), granite, rt), 2.0)
    uv_box(box('building', (34, 14, 14), (0, 15, 8.8), mat('CH_Facade', 0xffffff, 0, .6, tex=_tex('ch_facade.jpg', (512, 512), tile_tex((214, 208, 196), (186, 180, 170), 3))), rt), 3.0)
    for k in range(10):
        x = -11.25 + k * 2.5
        cyl(f'col{k}', .55, 9.0, (x, 3.6, 1.8), granite, rt, 24)
        box(f'col{k}_cap', (1.3, 1.3, .35), (x, 3.6, 10.95), granite, rt)
    box('entab', (26, 2.0, 1.6), (0, 3.6, 11.9), granite, rt)
    sign('court_name', ['KURO지방법원'], 10, 1.1, (0, 2.58, 11.9), (200, 196, 188), (60, 50, 40), rt, res=(1800, 200), emit=0)
    # scales emblem
    em = node('emblem', rt, (0, 2.5, 13.4))
    torus('em_ring', .7, .06, (0, 0, 0), mat('CH_Bronze', 0xa87a40, .9, .3), em, 32, 8, rot=(PI / 2, 0, 0))
    stick('em_post', (0, -.05, -.5), (0, -.05, .45), .03, mat('CH_Bronze', 0xa87a40, .9, .3), em, 6)
    stick('em_beam', (-.45, -.05, .35), (.45, -.05, .35), .02, mat('CH_Bronze', 0xa87a40, .9, .3), em, 6)
    for sx in (-1, 1): lathe(f'em_pan{sx}', [(.0, 0), (.15, .04)], (sx * .45, -.05, .05), mat('CH_Bronze', 0xa87a40, .9, .3), em, 16, close_top=False)
    doors = []
    for sx in (-1, 1):
        dg = node(f'door{sx}', rt, (sx * 1.6, 8.0, 1.8))
        box(f'door{sx}_p', (1.6, .12, 4.0), (-sx * .8, 0, 2.0), mat('CH_DoorB', 0x5a3a22, .7, .35), dg)
        for k in range(3): box(f'door{sx}_pan{k}', (1.2, .14, 1.0), (-sx * .8, 0, .7 + k * 1.3), mat('CH_DoorP', 0x6a4a2a, .7, .3), dg)
        doors.append((dg, sx))
    box('door_dark', (3.2, .05, 4.0), (0, 8.2, 3.8), mat('CH_Dark', 0x14100c, 0, .9), rt)
    flags = []
    for q, x in enumerate((-10, -8, 8, 10)):
        stick(f'fp{q}', (x, -3.5, 0), (x, -3.5, 9), .07, M_satin(), rt, 8)
        fg = node(f'flag{q}', rt, (x, -3.5, 8.7))
        plane_uv(f'flag{q}_p', 1.6, 1.0, (.8, 0, -.5), mat(f'CH_Flag{q % 2}', (0xf4f4f0, 0x2a4a8a)[q % 2], 0, .6, double=True), fg)
        flags.append(fg)
    # press pen
    for q in range(8):
        x = -7 + q * 2
        g = node(f'barr{q}', rt, (x, -4.5, 0))
        for sx in (-1, 1): stick(f'br{q}_l{sx}', (sx * .9, 0, 0), (sx * .9, 0, 1.0), .02, M_satin(), g, 6)
        stick(f'br{q}_top', (-.9, 0, 1.0), (.9, 0, 1.0), .02, M_satin(), g, 6)
        for k in range(6): stick(f'br{q}_v{k}', (-.75 + k * .3, 0, .2), (-.75 + k * .3, 0, 1.0), .008, M_satin(), g, 4)
        box(f'br{q}_tag', (.6, .01, .2), (0, -.02, .7), mat('CH_PressTag', 0x2a5ad8, 0, .5), g)
    for q in range(6): camera_tripod(f'tripod{q}', rt, (-6 + q * 2.4, -5.6, 0), 0)
    for q in range(4):
        g = node(f'boom{q}', rt, (-3 + q * 2, -5.0, 0))
        stick(f'boom{q}_p', (0, 0, 0), (0, 0, 1.6), .015, M_blackmatte(), g, 6)
        stick(f'boom{q}_arm', (0, 0, 1.6), (0, 2.2, 2.0), .012, M_blackmatte(), g, 6)
        cyl(f'boom{q}_mic', .05, .25, (0, 2.2, 2.0), mat('CH_Fuzz', 0x6a6a68, 0, 1.0), g, 10, rot=(PI / 2, 0, 0))
    ms = node('mic_stand', rt, (0, -1.0, 0))
    stick('ms_pole', (0, 0, 0), (0, 0, 1.3), .02, M_chrome(), ms, 6)
    for k in range(7):
        a = -.6 + k * .2; c = (0xd82a2a, 0x2a5ad8, 0xf0c020, 0x2a8a3a, 0xf4f4f0, 0x1a1a1a, 0xe86a2a)[k]
        stick(f'ms_mic{k}', (0, 0, 1.3), (.3 * math.sin(a), -.3 * math.cos(a), 1.5), .015, M_blackmatte(), ms, 6)
        box(f'ms_flag{k}', (.07, .07, .05), (.3 * math.sin(a), -.3 * math.cos(a), 1.48), mat(f'CH_Mic{k}', c, 0, .5), ms, rot=(0, 0, a))
        sphere(f'ms_head{k}', .03, (.32 * math.sin(a), -.32 * math.cos(a), 1.52), M_blackmatte(), ms, 8, 6)
    for q in range(5):
        x = -12 + q * 6
        bg = node(f'pbarr{q}', rt, (x, -8.5, 0))
        box(f'pb{q}_top', (2.0, .1, .2), (0, 0, .95), mat('CH_PBarr', 0xf0c020, 0, .5), bg)
        for sx in (-1, 1): box(f'pb{q}_l{sx}', (.08, .5, .9), (sx * .9, 0, .45), mat('CH_PBarr', 0xf0c020, 0, .5), bg)
        sign(f'pb{q}_t', ['POLICE'], 1.4, .16, (0, -.06, .95), (240, 192, 32), (20, 20, 20), bg, res=(560, 64), emit=0)
    sedan('car0', rt, (-4, -11.5, 0), 0); sedan('car1', rt, (3, -11.5, 0), 0)
    flashes = []
    fl = node('flashes', rt)
    for q in range(6):
        f = node(f'flash{q}', fl, (-6 + q * 2.4, -5.75, 1.6)); sphere(f'flash{q}_s', .06, (0, 0, 0), glow('CH_Flash', 0xffffff, 120), f, 8, 6); f.scale = OFF; flashes.append(f)
    lights = node('lights', rt)
    for k in range(8): box(f'uplight{k}', (.3, .3, .05), (-11.25 + k * 3.2, 2.6, 1.82), glow('CH_Up', 0xffe8c8, 20), lights)
    lights.scale = OFF
    D_ = 5.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for q, f in enumerate(flashes):
        ks = [(0, OFF)]
        for t in sorted(rr.uniform(.3, 4.6) for _ in range(4)): ks += [(t, OFF), (t + .02, (1, 1, 1)), (t + .08, OFF)]
        ks.append((D_, OFF2)); clip(f, 'flash', 'scale', ks)
    for k, fg in enumerate(flags): clip(fg, 'flags', 'rotation_euler', [(i / 10, (0, 0, .35 * math.sin(i / 10 * 4 + k))) for i in range(51)])
    for dg, sx in doors: clip(dg, 'doors', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (2.5, (0, 0, sx * 1.2)), (D_, (0, 0, sx * 1.2))])
    return rt

def prison_gate(rt):
    rr = random.Random(2012)
    uv_box(box('ground', (60, 40, .04), (0, -6, -.03), mat('PG_Ground', 0xffffff, 0, .9, tex='asphalt_col.jpg', ntex='asphalt_nrm.jpg'), rt), 4.0)
    conc = mat('PG_Conc', 0xffffff, 0, .9, tex='concrete_col.jpg', ntex='concrete_nrm.jpg')
    for sx in (-1, 1): uv_box(box(f'wall{sx}', (16, .6, 6.0), (sx * 12.5, 4, 3.0), conc, rt), 2.0)
    uv_box(box('gatehouse_l', (2.4, 3.0, 7.0), (-3.3, 4, 3.5), conc, rt), 2.0)
    uv_box(box('gatehouse_r', (2.4, 3.0, 7.0), (3.3, 4, 3.5), conc, rt), 2.0)
    uv_box(box('lintel', (4.18, 2.9, 1.4), (0, 4, 6.3), conc, rt), 2.0)
    sign('pg_name', ['KURO교도소'], 4.4, .7, (0, 2.48, 6.3), (190, 190, 186), (40, 40, 40), rt, res=(1320, 210), emit=0)
    box('gate_big', (4.2, .2, 5.4), (0, 4.0, 2.7), mat('PG_Gate', 0x3a4a58, .6, .4), rt)
    for k in range(6): box(f'gate_rib{k}', (4.2, .22, .08), (0, 3.98, .5 + k * .95), mat('PG_Gate2', 0x2a3640, .6, .4), rt)
    box('door_frame', (1.0, .25, 2.1), (1.2, 3.95, 1.05), mat('PG_Gate2', 0x2a3640, .6, .4), rt)
    door = node('door', rt, (.75, 3.86, 0))
    box('door_p', (.9, .06, 2.0), (.45, 0, 1.0), mat('PG_Door', 0x4a5a68, .6, .4), door)
    stick('door_handle', (.8, -.05, .95), (.8, -.05, 1.1), .015, M_satin(), door, 6)
    box('door_dark', (.9, .02, 2.0), (1.2, 4.05, 1.0), mat('PG_Dark', 0x0c0c0e, 0, .9), rt)
    # razor wire
    for sx in (-1, 1):
        for k in range(30):
            torus(f'razor{sx}{k}', .3, .008, (sx * (5 + k * .52), 4, 6.3), mat('PG_Wire', 0xb8bcc0, .9, .3), rt, 16, 3, rot=(0, PI / 2, k * .3))
        for k in range(6): stick(f'wpost{sx}{k}', (sx * (5 + k * 2.8), 4, 6.0), (sx * (5 + k * 2.8), 4, 6.7), .03, M_satin(), rt, 4)
    # watch tower
    tw = node('tower', rt, (-18, 5, 0))
    uv_box(box('tw_shaft', (2.2, 2.2, 9.0), (0, 0, 4.5), conc, tw), 2.0)
    box('tw_cab', (3.2, 3.2, 2.0), (0, 0, 10.0), conc, tw)
    for k in range(4): box(f'tw_win{k}', (2.6, .03, .8), (0, 0, 10.3), mat('PG_Win', 0x1a2028, .2, .05, coat=1), tw, rot=(0, 0, k * PI / 2)) if False else None
    for k, (dx, dy, rz) in enumerate(((0, -1.62, 0), (1.62, 0, PI / 2), (0, 1.62, PI), (-1.62, 0, -PI / 2))): box(f'tw_win{k}', (2.6, .03, .8), (dx, dy, 10.3), mat('PG_Win', 0x1a2028, .2, .05, coat=1), tw, rot=(0, 0, rz))
    box('tw_roof', (3.8, 3.8, .2), (0, 0, 11.1), mat('PG_Roof', 0x3a3e44, .3, .5), tw)
    sl = node('searchlight', tw, (1.2, -1.7, 11.2))
    cyl('sl_body', .25, .4, (0, 0, 0), M_satin(), sl, 16, rot=(PI / 2, 0, 0))
    cyl('sl_lens', .23, .02, (0, -.21, 0), glow('PG_SL', 0xfff8e8, 60), sl, 16, rot=(PI / 2, 0, 0))
    beam = node('sl_beam', sl, (0, -.2, 0))
    cyl('sl_beam_c', .23, 12.0, (0, 0, 0), mat('PG_Beam2', 0xfff8e8, 0, .9, alpha=.02, emit=0xfff8e8, emit_s=.25), beam, 16, r2=1.6, rot=(PI / 2, 0, 0))
    # guard booth
    gb = node('booth', rt, (6.5, 0, 0))
    rbox('gb_body', (1.8, 1.8, 2.4), (0, 0, 1.2), mat('PG_Booth', 0xe8e8e4, .1, .5), gb, .03)
    box('gb_win', (1.4, .03, .8), (0, -.91, 1.6), mat('PG_Win', 0x1a2028, .2, .05, coat=1), gb)
    box('gb_roof', (2.2, 2.2, .15), (0, 0, 2.45), mat('PG_Roof', 0x3a3e44, .3, .5), gb)
    # van + bench with tofu
    van = node('van', rt, (-3, -6, 0), (0, 0, 0))
    rbox('van_body', (5.0, 2.0, 1.8), (0, 0, 1.25), mat('CH_Black', 0x0a0a0c, .5, .18, coat=1), van, .2)
    box('van_win', (1.0, 2.02, .6), (1.9, 0, 1.75), mat('CH_Glass', 0x10141a, .3, .05, coat=1), van)
    box('van_side', (2.6, 2.02, .55), (-.4, 0, 1.75), mat('CH_Glass', 0x10141a, .3, .05, coat=1), van)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'van_w{sx}{sy}', .36, .25, (sx * 1.7, sy * .9, .36), M_blackmatte(), van, 18, rot=(PI / 2, 0, 0))
    bench = node('bench', rt, (4.5, -3.0, 0))
    for k in range(4): box(f'bn_s{k}', (1.6, .09, .04), (0, -.15 + k * .1, .45), M_walnut(), bench)
    for sx in (-1, 1): box(f'bn_l{sx}', (.05, .45, .45), (sx * .7, 0, .225), M_blackmatte(), bench)
    cyl('tofu_plate', .14, .015, (4.2, -3.0, .47), mat('PG_Plate', 0xf4f4f0, 0, .2), rt, 20)
    rbox('tofu', (.14, .1, .07), (4.2, -3.0, .52), mat('PG_Tofu', 0xf6f2e4, 0, .5), rt, .01)
    # trees + flag
    wind = node('wind_grp', rt)
    for q, x in enumerate((-9, 9, -14, 14)):
        cyl(f'tr{q}', .15, 3.0, (x, 1.5, 0), mat('PG_Bark', 0x4a3a2e, 0, .9), rt, 8)
        tg = node(f'tree{q}', wind, (x, 1.5, 3.0))
        for k in range(14): sphere(f'tr{q}_f{k}', rr.uniform(.35, .55), (rr.uniform(-.9, .9), rr.uniform(-.9, .9), rr.uniform(0, 1.4)), mat('PG_Leaf', 0x3a5a2a, 0, .8), tg, 8, 6)
    stick('flagpole', (8.5, 2, 0), (8.5, 2, 8), .06, M_satin(), rt, 8)
    flag = node('flag', wind, (8.5, 2, 7.7)); plane_uv('flag_p', 1.6, 1.0, (.8, 0, -.5), mat('PG_Flag', 0xf4f4f0, 0, .6, double=True), flag)
    lights = node('lights', rt)
    for x in (-6, 6): box(f'wl{x}', (.4, .2, .2), (x, 3.65, 5.0), glow('PG_WL', 0xffd8a0, 40), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(door, 'gate', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (2.2, (0, 0, -1.4)), (D_, (0, 0, -1.4))])
    clip(sl, 'searchlight', 'rotation_euler', [(i / 10, (.35, 0, .9 * math.sin(i / 10 * .9))) for i in range(61)])
    for k, tg in enumerate([o for o in wind.children if o.name.startswith('tree')]):
        clip(tg, 'wind', 'rotation_euler', [(i / 10, (.04 * math.sin(i / 10 * 2 + k), .03 * math.cos(i / 10 * 1.6 + k), 0)) for i in range(61)])
    clip(flag, 'wind', 'rotation_euler', [(i / 10, (0, 0, .35 * math.sin(i / 10 * 4))) for i in range(61)])
    return rt

for f in (courthouse_front, prison_gate): f.keep_origin = True
ASSETS = {'ka_set_courthouse_front': courthouse_front, 'ka_set_prison_gate': prison_gate}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
