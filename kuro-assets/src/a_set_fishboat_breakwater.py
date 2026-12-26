"""Sets: a small fishing boat at sea and a harbour breakwater with tetrapods.
ka_set_fishing_boat: KURO호 (11 m coastal fishing boat): a tapered hull with rub rails and tyre fenders, a wheelhouse
  with windows, wipers, an antenna and radar, a mast with work lamps and a string of five-colour flags, a net pile,
  orange buoys, fish crates and ice boxes, a hauling winch, rope coils, life rings and the sea around it.  Clips:
  'illuminate' (deck lamps), 'rock' (the boat rolls on the swell), 'flags' (the flags wave), 'winch' (the drum turns).
ka_set_breakwater: KURO항 방파제 (60 m): a concrete pier with a walkway, railings and bollards, banks of tetrapods on
  both sides, a red beacon tower at the end, anglers' gear (rods on holders, cooler, folding chairs, bucket), the sea
  and gulls.  Clips: 'illuminate', 'beacon' (the beacon flashes), 'waves' (the sea surface heaves), 'gulls' (gulls
  circle overhead).
All names fictional.  run: python3 a_set_fishboat_breakwater.py [name ...]"""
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

def sea(rt, name, size, z, col=0x1a3a52):
    return uv_box(box(name, (size, size, .05), (0, 0, z), mat(name + '_M', col, .1, .08, ntex='water_nrm.jpg' if os.path.exists(os.path.join(os.path.dirname(__file__), '..', 'tex', 'water_nrm.jpg')) else 'concrete_nrm.jpg', nstr=.6, coat=1), rt), 6.0)

def gull(name, parent, loc):
    g = node(name, parent, loc)
    sphere(f'{name}_b', .12, (0, 0, 0), mat('GL_White', 0xf4f4f0, 0, .6), g, 10, 8, scale=(1.8, .8, .8))
    sphere(f'{name}_h', .06, (.2, 0, .05), mat('GL_White', 0xf4f4f0, 0, .6), g, 8, 6)
    cyl(f'{name}_bk', .012, .06, (.25, 0, .05), mat('GL_Beak', 0xf0b020, 0, .5), g, 6, rot=(0, PI / 2, 0))
    for sy in (-1, 1): box(f'{name}_w{sy}', (.22, .5, .015), (0, sy * .28, .03), mat('GL_Wing', 0xd8dcdc, 0, .6), g, rot=(sy * .25, 0, 0))
    return g

def fishing_boat(rt):
    rr = random.Random(197)
    sea(rt, 'sea', 400, -.4)
    boat = node('boat', rt)
    hull = mat('FB_Hull', 0xf0f0ec, .1, .4, coat=.5); blue = mat('FB_Blue', 0x2a5aa8, .1, .4, coat=.5); red = mat('FB_Red', 0xb82a1a, .1, .5)
    L = 11.0
    # hull: mid body + tapered bow
    box('hull_mid', (7.0, 3.2, 1.6), (-1.0, 0, .1), hull, boat)
    box('hull_band', (7.02, 3.22, .25), (-1.0, 0, .75), blue, boat)
    box('hull_bottom', (7.0, 3.0, .5), (-1.0, 0, -.6), red, boat)
    for k in range(6):
        t = k / 5; w = 3.2 * (1 - t * .85); x = 2.5 + t * 2.4
        box(f'bow{k}', (.5, w, 1.6 + t * .3), (x, 0, .1 + t * .15), hull, boat)
        box(f'bow{k}_band', (.52, w + .02, .25), (x, 0, .75 + t * .15), blue, boat)
        box(f'bow{k}_bot', (.5, w * .9, .5), (x, 0, -.6 + t * .2), red, boat)
    box('deck', (9.0, 2.9, .06), (-.2, 0, .93), mat('FB_Deck', 0xffffff, 0, .7, tex='wood_pine_col.jpg'), boat)
    for sy in (-1, 1):
        box(f'bulwark{sy}', (8.8, .08, .45), (-.3, sy * 1.55, 1.15), hull, boat)
        box(f'rubrail{sy}', (8.8, .12, .1), (-.3, sy * 1.62, .7), mat('FB_Rub', 0x3a3a3a, 0, .6), boat)
        for q in range(5): torus(f'tyre{sy}{q}', .25, .09, (-4 + q * 1.8, sy * 1.7, .45), M_blackmatte(), boat, 20, 8, rot=(PI / 2, 0, 0))
        sign(f'name{sy}', ['KURO호'], 1.6, .4, (1.4, sy * 1.615, .4), (240, 240, 236), (30, 60, 140), boat, res=(640, 160), emit=0, rot=(0, 0, 0 if sy < 0 else PI))
    box('transom', (.1, 3.2, 1.0), (-4.5, 0, .6), hull, boat)
    # wheelhouse
    wh = node('wheelhouse', boat, (-.2, 0, .96))
    box('wh_body', (2.4, 2.2, 1.9), (0, 0, .95), hull, wh)
    box('wh_roof', (2.7, 2.4, .1), (0, 0, 1.95), blue, wh)
    for q in range(3): box(f'wh_win{q}', (.03, .58, .55), (1.21, -.66 + q * .66, 1.45), mat('FB_Win', 0x2a3a4a, .2, .05, coat=1), wh)
    for sy in (-1, 1):
        box(f'wh_side_win{sy}', (1.4, .03, .5), (0, sy * 1.11, 1.45), mat('FB_Win', 0x2a3a4a, .2, .05, coat=1), wh)
        box(f'wh_door{sy}', (.7, .04, 1.6), (-.6, sy * 1.12, .8), mat('FB_Door', 0xd8d8d4, .1, .5), wh)
    for q in range(2): stick(f'wh_wiper{q}', (1.23, -.5 + q * .66, 1.22), (1.23, -.3 + q * .66, 1.6), .008, M_blackmatte(), wh, 4)
    cyl('radar_post', .05, .4, (0, .6, 2.0), M_satin(), wh, 8)
    box('radar', (.9, .1, .08), (0, .6, 2.42), mat('FB_Radar', 0xf0f0ee, 0, .4), wh)
    stick('antenna', (-.8, -.8, 2.0), (-.8, -.8, 3.6), .015, mat('FB_Ant', 0xf4f4f0, 0, .4), wh, 6)
    sign('wh_no', ['KR-197'], 1.0, .25, (1.215, 0, .6), (240, 240, 236), (20, 20, 20), wh, res=(400, 100), emit=0, rot=(0, 0, PI / 2))
    # mast + lamps + flags
    stick('mast', (2.2, 0, .96), (2.2, 0, 6.0), .07, M_satin(), boat, 8)
    stick('boom', (2.2, 0, 4.0), (-3.8, 0, 2.2), .04, M_satin(), boat, 8)
    lights = node('lights', boat)
    for q, z in enumerate((3.2, 4.4)):
        for sy in (-1, 1):
            box(f'lamp{q}{sy}', (.25, .2, .2), (2.2, sy * .25, z), M_satin(), boat)
            box(f'lamp{q}{sy}_g', (.02, .17, .17), (2.07, sy * .25, z), glow('FB_Lamp', 0xfff0d0, 40), lights)
    flags = node('flags', boat, (2.2, 0, 5.9))
    stick('flag_line', (0, 0, 0), (2.6, 0, -4.8), .004, mat('FB_Line', 0xd8d8d0, 0, .6), flags, 4)
    pal = (0xd82a2a, 0xf0d020, 0x2a8a3a, 0x2a5ad8, 0xf4f4f0)
    flist = []
    for k in range(10):
        t = (k + .5) / 10
        fg = node(f'flag{k}', flags, (2.6 * t, 0, -4.8 * t))
        plane_uv(f'flag{k}_p', .35, .25, (.18, 0, -.14), mat(f'FB_Flag{k % 5}', pal[k % 5], 0, .6, double=True), fg, rot=(0, 0, PI / 2))
        flist.append(fg)
    # deck gear
    for k in range(5):
        rbox(f'crate{k}', (.6, .4, .3), (-3.2 + (k % 3) * .65, -.7 + (k // 3) * .45, 1.11 + (k // 3) * .0), mat(f'FB_Crate{k % 2}', (0x2a5ad8, 0xe8c030)[k % 2], 0, .5), boat, .03)
        for f in range(4): sphere(f'fish{k}_{f}', .06, (-3.2 + (k % 3) * .65 + rr.uniform(-.2, .2), -.7 + (k // 3) * .45 + rr.uniform(-.1, .1), 1.27), mat('FB_Fish', 0x9aa8b8, .5, .3, coat=.6), boat, 8, 6, scale=(2.2, .7, .6))
    for k in range(2): rbox(f'icebox{k}', (.9, .55, .55), (-2.4 + k * 1.0, .85, 1.24), mat('FB_Ice', 0xf4f4f0, 0, .4), boat, .05)
    for k in range(18): sphere(f'net{k}', rr.uniform(.25, .4), (-3.6 + rr.uniform(-.4, .6), .6 + rr.uniform(-.3, .3), 1.05 + rr.uniform(0, .2)), mat('FB_Net', 0x2a6a4a, 0, .9), boat, 10, 8, scale=(1.4, 1, .45))
    for k in range(8): sphere(f'buoy{k}', .16, (-4.1 + (k % 4) * .35, -1.2 + (k // 4) * .3, 1.12), mat('FB_Buoy', 0xf06a14, 0, .4, coat=.5), boat, 12, 8)
    win = node('winch', boat, (1.5, .9, 1.25))
    cyl('winch_drum', .25, .5, (0, -.25, 0), mat('FB_Winch', 0xd8a020, .3, .4), win, 20, rot=(PI / 2, 0, 0))
    for k in range(4): box(f'winch_spoke{k}', (.03, .52, .45), (0, 0, 0), M_satin(), win, rot=(k * PI / 4, 0, 0))
    box('winch_base', (.5, .6, .3), (1.5, .9, 1.0), M_satin(), boat)
    for k in range(3): torus(f'rope{k}', .25, .04, (.6 + k * .1, -1.0, 1.0 + k * .07), mat('FB_Rope', 0xd8c890, 0, .8), boat, 20, 6)
    for sy in (-1, 1):
        torus(f'lifering{sy}', .3, .07, (-.2, sy * 1.12, 2.0), mat('FB_Ring', 0xf06a14, 0, .5), boat, 24, 8, rot=(PI / 2, 0, 0))
    D_ = 6.0
    lights.scale = OFF
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(boat, 'rock', 'rotation_euler', [(i / 10, (.06 * math.sin(i / 10 * 1.6), .025 * math.sin(i / 10 * 1.1 + .7), 0)) for i in range(61)])
    for k, fg in enumerate(flist):
        clip(fg, 'flags', 'rotation_euler', [(i / 10, (0, 0, .5 * math.sin(i / 10 * 5 + k * .7))) for i in range(61)])
    clip(win, 'winch', 'rotation_euler', [(0, (0, 0, 0)), (D_, (D_ * 2.5, 0, 0))], linear=True)
    return rt

def tetrapod(name, parent, loc, rot, m, s=1.0):
    g = node(name, parent, loc, rot)
    dirs = ((0, 0, 1), (.943, 0, -.333), (-.471, .816, -.333), (-.471, -.816, -.333))
    for k, (dx, dy, dz) in enumerate(dirs):
        a = math.atan2(dy, dx); el = math.acos(dz)
        cyl(f'{name}_leg{k}', .42 * s, 1.1 * s, (0, 0, 0), m, g, 10, r2=.24 * s, rot=(0, el, a))
    sphere(f'{name}_c', .45 * s, (0, 0, 0), m, g, 10, 8)
    return g

def breakwater(rt):
    rr = random.Random(1972)
    L = 60.0
    sea(rt, 'sea', 400, -.6, 0x1e4a5e)
    waves = node('waves', rt, (0, 0, 0))
    for q in range(40):
        box(f'foam{q}', (rr.uniform(.5, 1.4), .12, .01), (rr.uniform(-30, 30), rr.choice((-1, 1)) * rr.uniform(4.6, 6.0), -.55), mat('BR_Foam2', 0xe8f0f0, 0, .8, alpha=.25), waves, rot=(0, 0, rr.uniform(-.2, .2)))
    conc = mat('BR_Conc', 0xffffff, 0, .85, tex='concrete_col.jpg', ntex='concrete_nrm.jpg')
    uv_box(box('pier', (L, 4.0, 3.2), (0, 0, -1.6 + 1.0), conc, rt), 2.0)
    uv_box(box('walk', (L, 2.6, .15), (0, -.4, 1.08), mat('BR_Walk', 0xffffff, 0, .8, tex='concrete_col.jpg'), rt), 2.0)
    uv_box(box('parapet', (L, .6, 1.2), (0, 1.6, 1.6), conc, rt), 2.0)
    for q in range(31):
        x = -30 + q * 2
        stick(f'rp{q}', (x, -1.9, 1.0), (x, -1.9, 2.0), .03, mat('BR_Rail', 0xf0c020, .3, .5), rt, 6)
    for z in (1.5, 2.0): stick(f'rail{z}', (-30, -1.9, z), (30, -1.9, z), .03, mat('BR_Rail', 0xf0c020, .3, .5), rt, 6)
    for q in range(5): cyl(f'bollard{q}', .18, .4, (-24 + q * 12, -1.4, 1.15), mat('BR_Boll', 0x2a2a2a, .5, .5), rt, 14)
    tm = mat('BR_Tetra', 0xffffff, 0, .9, tex='concrete_col.jpg', ntex='concrete_nrm.jpg')
    for sy in (-1, 1):
        for q in range(26):
            x = -30 + q * 2.3 + rr.uniform(-.4, .4); y = sy * (2.6 + rr.uniform(0, 1.6)); z = rr.uniform(-.6, .4)
            tetrapod(f'tp{sy}{q}', rt, (x, y, z), (rr.uniform(0, PI), rr.uniform(0, PI), rr.uniform(0, PI)), tm, rr.uniform(.85, 1.15))
    # beacon tower
    bt = node('beacon_tower', rt, (28, 0, 1.0))
    cyl('bt_base', 1.2, .5, (0, 0, 0), conc, bt, 24)
    for k in range(5): cyl(f'bt_seg{k}', .8 - k * .05, 1.0, (0, 0, .5 + k * 1.0), mat(f'BR_BT{k % 2}', (0xd82a1a, 0xf4f4f0)[k % 2], 0, .5), bt, 24, r2=.75 - k * .05)
    cyl('bt_gallery', 1.0, .1, (0, 0, 5.5), mat('BR_BTR', 0x2a2a2a, .5, .5), bt, 24)
    for k in range(12):
        a = k * PI / 6; stick(f'bt_rail{k}', (math.cos(a) * .95, math.sin(a) * .95, 5.6), (math.cos(a) * .95, math.sin(a) * .95, 6.1), .015, M_satin(), bt, 4)
    torus('bt_ring', .95, .02, (0, 0, 6.1), M_satin(), bt, 24, 4)
    cyl('bt_lantern', .35, .6, (0, 0, 5.6), mat('BR_Glass', 0xffe8e0, 0, .05, alpha=.4), bt, 16)
    beacon = node('beacon', bt, (0, 0, 5.9)); sphere('beacon_s', .22, (0, 0, 0), glow('BR_Beacon', 0xff2a1a, 80), beacon, 12, 8)
    lathe('bt_cap', [(.4, 0), (.05, .35)], (0, 0, 6.2), mat('BR_BTR', 0x2a2a2a, .5, .5), bt, 16)
    # anglers' gear
    for q, x in enumerate((-12, -6, 4)):
        stick(f'rod{q}', (x, -1.7, 1.2), (x - .8, -4.5, 4.0), .012, mat('BR_Rod', 0x1a1a1a, .3, .3), rt, 6)
        stick(f'rod{q}_line', (x - .8, -4.5, 4.0), (x - 1.0, -7.0, -.5), .002, mat('BR_Line', 0xf8f8f8, 0, .5), rt, 3)
        box(f'rod{q}_holder', (.08, .08, .4), (x, -1.75, 1.3), M_satin(), rt)
    rbox('cooler', (.6, .4, .4), (-9, -1.0, 1.36), mat('BR_Cooler', 0x2a8ad8, 0, .4), rt, .04)
    box('cooler_lid', (.62, .42, .06), (-9, -1.0, 1.58), mat('BR_CoolerLid', 0xf4f4f0, 0, .4), rt)
    for q, x in enumerate((-10.5, -7.5)):
        cg = node(f'chair{q}', rt, (x, -.6, 1.15), (0, 0, PI))
        for sx in (-1, 1): stick(f'ch{q}_leg{sx}', (sx * .25, -.2, 0), (sx * .25, .25, .4), .012, M_satin(), cg, 4)
        box(f'ch{q}_seat', (.5, .45, .02), (0, 0, .4), mat('BR_Chair', 0x2a5a3a, 0, .7), cg)
        box(f'ch{q}_back', (.5, .02, .45), (0, .24, .65), mat('BR_Chair', 0x2a5a3a, 0, .7), cg, rot=(-.2, 0, 0))
    cyl('bucket', .15, .3, (-8.2, -1.3, 1.15), mat('BR_Bucket', 0xd8402a, 0, .5), rt, 16, r2=.18)
    gl = node('gulls', rt, (0, 0, 0))
    gulls = []
    for k in range(5):
        g = gull(f'gull{k}', gl, (0, 0, 0)); gulls.append((g, k))
    lights = node('lights', rt)
    for q in range(6): stick(f'lp{q}', (-25 + q * 10, 1.3, 2.2), (-25 + q * 10, 1.3, 5.5), .06, M_satin(), rt, 8); box(f'lph{q}', (.5, .25, .1), (-25 + q * 10, 1.0, 5.5), glow('BR_Lamp', 0xffd8a0, 40), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    bk = []
    for i in range(13):
        t = i * .5; bk += [(t, (1, 1, 1)), (t + .25, OFF)]
    beacon.scale = (1, 1, 1)
    clip(beacon, 'beacon', 'scale', [k for k in bk if k[0] <= D_])
    clip(waves, 'waves', 'location', [(i / 10, (0, 0, .12 * math.sin(i / 10 * 1.7))) for i in range(61)])
    for g, k in gulls:
        r = 6 + k * 1.5; z = 7 + k * .8; ph = k * 1.3
        kk = []; rk = []
        for i in range(31):
            t = i / 5; a = ph + t * .6
            kk.append((t, (-5 + r * math.cos(a), -6 + r * math.sin(a), z + .4 * math.sin(t * 2))))
            rk.append((t, (.3 * math.sin(t * 3), 0, a + PI / 2)))
        clip(g, 'gulls', 'location', kk); clip(g, 'gulls', 'rotation_euler', rk)
    return rt

for f in (fishing_boat, breakwater): f.keep_origin = True
ASSETS = {'ka_set_fishing_boat': fishing_boat, 'ka_set_breakwater': breakwater}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
