"""Batch 31: first-person (POV) kits for 9:16 shorts.  Camera sits at the origin-ish eye point named 'pov_eye' (an Empty)
looking along +Y; put your three.js camera at that node's world position.  Hands are stylized, with animated fingers.
run: python3 a_pov.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from a_buildings import M_steel, M_oak, M_conc

TEAL, MAG = 0x15aba4, 0xdb078f
def M_glow(name, col, s=6.0): return mat(name, col, 0, .4, emit=col, emit_s=s)
def M_skin(): return mat('Skin', 0xe6b89a, 0, .55, coat=.15)
def M_sleeve(): return mat('SleeveGray', 0x3a3e46, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.6)

def eye(rt, loc):
    e = bpy.data.objects.new('pov_eye', None); link(e, rt); e.location = loc; e.empty_display_type = 'ARROWS'; return e

def hand(name, parent, loc, rot, side=1, scale=1.0):
    """stylized right(side=1)/left(-1) hand: fingers point +Y, back of hand +Z. Returns (root, {finger: (base, mid)})."""
    S = M_skin()
    h = bpy.data.objects.new(name, None); link(h, parent); h.location = loc; h.rotation_euler = rot; h.scale = (scale, scale, scale)
    sphere(f'{name}_palm', .043, (0, 0, 0), S, h, 24, 14, (1.0, 1.1, .38))
    cyl(f'{name}_wrist', .03, .12, (0, -.04, 0), S, h, 16, rot=(math.pi / 2, 0, 0)).scale = (1.25, 1, .8)
    cyl(f'{name}_cuff', .042, .22, (0, -.12, 0), M_sleeve(), h, 20, rot=(math.pi / 2, 0, 0)).scale = (1.15, 1, .9)
    fingers = {}
    for i, (fx, L) in enumerate(((-.03, .032), (-.01, .038), (.01, .036), (.029, .028))):
        fx *= side
        b = bpy.data.objects.new(f'{name}_f{i}', None); link(b, h); b.location = (fx, .045, 0)
        cyl(f'{name}_f{i}_a', .0085, L, (0, 0, 0), S, b, 12, rot=(-math.pi / 2, 0, 0))
        m = bpy.data.objects.new(f'{name}_f{i}_mid', None); link(m, b); m.location = (0, L, 0)
        sphere(f'{name}_f{i}_k', .0088, (0, 0, 0), S, m, 12, 8)
        cyl(f'{name}_f{i}_b', .008, L * .85, (0, 0, 0), S, m, 12, rot=(-math.pi / 2, 0, 0))
        sphere(f'{name}_f{i}_tip', .008, (0, L * .85, 0), S, m, 12, 8)
        box(f'{name}_f{i}_nail', (.009, .01, .002), (0, L * .8, .0075), mat('Nail', 0xf2d0c0, 0, .3, coat=.6), m)
        fingers[i] = (b, m)
    tb = bpy.data.objects.new(f'{name}_thumb', None); link(tb, h); tb.location = (-.04 * side, .005, -.005); tb.rotation_euler = (0, 0, .7 * side)
    cyl(f'{name}_th_a', .011, .03, (0, 0, 0), S, tb, 12, rot=(-math.pi / 2, 0, 0))
    tm = bpy.data.objects.new(f'{name}_thumb_mid', None); link(tm, tb); tm.location = (0, .03, 0)
    sphere(f'{name}_th_k', .011, (0, 0, 0), S, tm, 12, 8)
    cyl(f'{name}_th_b', .0105, .026, (0, 0, 0), S, tm, 12, rot=(-math.pi / 2, 0, 0))
    sphere(f'{name}_th_tip', .0105, (0, .026, 0), S, tm, 12, 8)
    fingers['thumb'] = (tb, tm)
    return h, fingers

def curl(fingers, keys_by_finger, clip_name):
    """keys_by_finger: {finger: [(t, base_x, mid_x)]}"""
    for f, ks in keys_by_finger.items():
        b, m = fingers[f]
        clip(b, clip_name, 'rotation_euler', [(t, (bx, b.rotation_euler.y, b.rotation_euler.z)) for t, bx, mx in ks])
        clip(m, clip_name, 'rotation_euler', [(t, (mx, 0, 0)) for t, bx, mx in ks])

# ------------------------------------------------------------ hands holding a phone ('scroll' feed, 'tap')
def pov_phone(rt):
    eye(rt, (0, 0, 1.55))
    g = bpy.data.objects.new('phone_rig', None); link(g, rt); g.location = (0, .32, 1.36); g.rotation_euler = (math.radians(55), 0, 0)
    ph = bpy.data.objects.new('phone', None); link(ph, g)
    box('phone_body', (.072, .152, .008), (0, 0, 0), mat('PhoneBody', 0x1b1d21, .6, .3), ph, bev=.006)
    box('phone_screen_bezel', (.068, .148, .001), (0, 0, .0041), mat('Bezel', 0x050505, 0, .1), ph)
    # feed: a strip of cards masked by the phone's screen height; scrolls upward
    feed = bpy.data.objects.new('feed', None); link(feed, ph); feed.location = (0, 0, .0046)
    cols = [TEAL, MAG, 0xffc04a, 0x2e9be6, 0xe8402c]
    times = [(0, 0), (.4, 0), (.7, 1), (1.2, 1), (1.5, 2), (2.0, 2)]
    for k in range(5):
        cd = bpy.data.objects.new(f'card{k}', None); link(cd, feed)
        box(f'card_bg{k}', (.062, .044, .0004), (0, 0, 0), mat(f'FeedCard{k}', cols[k], 0, .4, emit=cols[k], emit_s=1.4), cd)
        box(f'card_line{k}', (.04, .004, .0006), (-.008, -.016, .0002), mat('FeedText', 0xffffff, 0, .4, emit=0xffffff, emit_s=1.5), cd)
        sphere(f'card_av{k}', .005, (-.024, .015, .0004), mat('FeedAvatar', 0xffffff, 0, .4, emit=0xffffff, emit_s=1.5), cd, 10, 6, (1, 1, .1))
        lk, sk = [], []
        for t, step in times:
            y = .05 - k * .05 + step * .05
            vis = 1.0 if -.06 < y < .06 else 0.0
            lk.append((t, (0, y, 0))); sk.append((t, (1, vis if vis else .001, 1)))
        cd.location = lk[0][1]; cd.scale = sk[0][1]
        clip(cd, 'scroll', 'location', lk); clip(cd, 'scroll', 'scale', sk)
    box('screen_glass', (.068, .148, .0006), (0, 0, .0052), mat('ScreenGlass', 0x0b0c10, 0, .03, coat=1, alpha=.25), ph)
    cyl('camera_bump', .008, .002, (-.022, .06, -.005), mat('Lens', 0x050505, .5, .1, coat=1), ph, 16)
    # right hand cradles from below, thumb over screen; left hand supports
    rh, rf = hand('hand_r', g, (.03, -.04, -.03), (0, -.25, .15), side=1)
    lh, lf = hand('hand_l', g, (-.04, -.06, -.035), (0, .5, -.3), side=-1)
    for fs in (rf, lf):
        for i in range(4): fs[i][0].rotation_euler = (-1.1, 0, 0); fs[i][1].rotation_euler = (-1.2, 0, 0)
    rf['thumb'][0].rotation_euler = (.25, 0, .3); rf['thumb'][1].rotation_euler = (.2, 0, 0)
    curl(rf, {'thumb': [(0, .25, .2), (.4, .25, .2), (.55, .45, .05), (.7, .25, .2), (1.2, .25, .2), (1.35, .45, .05), (1.5, .25, .2), (2.0, .25, .2)]}, 'scroll')
    curl(rf, {'thumb': [(0, .25, .2), (.15, .5, .35), (.3, .25, .2)]}, 'tap')
    rest(0)

# ------------------------------------------------------------ driver's seat ('steer', 'wipe')
def pov_car(rt):
    eye(rt, (0, 0, 1.2))
    Dk = mat('DashBlack', 0x1b1d21, 0, .55); Tr = mat('DashTrim', 0x6a6e76, .5, .35)
    dash = MB()
    dash.box((1.6, .5, .25), (0, .8, .78), 0)
    dash.box((1.6, .35, .1), (0, .62, .9), 0, rx=-.25)
    dash.box((.5, .25, .35), (.3, .62, .55), 0)
    dash.box((1.6, .04, .04), (0, .58, .84), 1)
    dash.done('dashboard', [Dk, Tr], rt, uv=1.0)
    # gauges + center screen with map
    for x, s in ((-.12, .055), (.06, .055)):
        cyl(f'gauge{x}', s, .02, (x - .04, .6, .92), mat('GaugeFace', 0x0b0c10, 0, .3, emit=0x15aba4, emit_s=.5), rt, 32, rot=(math.radians(70), 0, 0))
        n = box(f'needle{x}', (.004, .002, .045), (x - .04, .59, .94), M_glow('Needle', 0xff5030, 6), rt)
        n.rotation_euler = (math.radians(70), 0, .6)
        clip(n, 'steer', 'rotation_euler', [(0, (math.radians(70), 0, .6)), (2, (math.radians(70), 0, -.2)), (4, (math.radians(70), 0, .6))])
    sc = box('center_screen', (.24, .015, .15), (.32, .66, .98), mat('MapScreen', 0x0f2030, 0, .2, emit=0x2a5a7a, emit_s=1.2), rt, bev=.005)
    sc.rotation_euler = (-.2, 0, 0)
    tube('map_route', [Vector((.24, .652, .93)), Vector((.3, .652, .98)), Vector((.36, .652, .97)), Vector((.4, .652, 1.03))], .003, M_glow('Route', 0x2ee67a, 6), rt, 4)
    # steering wheel on a pivot
    sw = bpy.data.objects.new('steering_wheel', None); link(sw, rt); sw.location = (-.03, .45, .88); sw.rotation_euler = (math.radians(-65), 0, 0)
    torus('wheel_rim', .19, .018, (0, 0, 0), mat('WheelLeather', 0xffffff, 0, .5, tex='leather_black_col.jpg', ntex='leather_black_nrm.jpg', nstr=.6), sw, 64, 12)
    cyl('wheel_hub', .06, .05, (0, 0, -.025), Dk, sw, 24)
    text('wheel_logo', 'K', .04, (0, 0, .03), Tr, sw, .003, rot=(0, 0, 0))
    for a in (0, math.pi, -math.pi / 2):
        tube(f'spoke{a}', [Vector((0, 0, 0)), Vector((math.cos(a) * .18, math.sin(a) * .18, 0))], .015, Dk, sw, 8)
    cyl('column', .04, .3, (0, 0, -.32), Dk, sw, 16)
    for s in (-1, 1):
        a = math.radians(-30 if s > 0 else -150)
        hh, hf = hand(f'hand_{"r" if s > 0 else "l"}', sw, (math.cos(a) * .14, math.sin(a) * .14, -.035), (-1.0, math.pi, a - math.pi / 2), side=-s, scale=1.05)
        for i in range(4): hf[i][0].rotation_euler = (-1.3, 0, 0); hf[i][1].rotation_euler = (-1.4, 0, 0)
    clip(sw, 'steer', 'rotation_euler', [(0, (math.radians(-65), 0, 0)), (1, (math.radians(-65), 0, .6)), (2.5, (math.radians(-65), 0, -.3)), (4, (math.radians(-65), 0, 0))])
    # windshield frame, glass, rear-view mirror, wipers, sun visors, road outside
    for s in (-1, 1): tube(f'a_pillar{s}', [Vector((s * .8, .85, .85)), Vector((s * .7, .35, 1.45))], .05, Dk, rt, 10)
    box('roof_liner', (1.6, .8, .05), (0, .2, 1.48), mat('Headliner', 0xd8d4cc, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.3), rt)
    ws = mesh_obj('windshield', [(-.8, .85, .85), (.8, .85, .85), (.7, .35, 1.45), (-.7, .35, 1.45)], [(0, 1, 2, 3)], mat('Windshield', 0xeaf2f6, 0, .02, transm=.95, alpha=.15), rt)
    box('mirror', (.22, .03, .07), (0, .72, 1.3), Dk, rt, bev=.01)
    box('mirror_glass', (.2, .005, .055), (0, .705, 1.3), mat('Mirror', 0xf2f4f6, 1, .02), rt)
    for s in (-1, 1): box(f'visor{s}', (.35, .25, .02), (s * .38, .38, 1.44), mat('Headliner', 0xd8d4cc, 0, .9), rt, bev=.01)
    for s in (-1, 1):
        wp = bpy.data.objects.new(f'wiper{s}', None); link(wp, rt); wp.location = (s * .45 - .15, .86, .86); wp.rotation_euler = (math.radians(-40), 0, 0)
        box(f'wiper_arm{s}', (.55, .01, .01), (.27, 0, 0), Dk, wp)
        clip(wp, 'wipe', 'rotation_euler', [(0, (math.radians(-40), 0, 0)), (.5, (math.radians(-40), -1.4, 0)), (1, (math.radians(-40), 0, 0))])
    road = box('road', (6, 40, .02), (0, 20, -.2), mat('Asphalt', 0xffffff, 0, .9, tex='asphalt_col.jpg', ntex='asphalt_nrm.jpg', nstr=.5), rt)
    uv_box(road, 3)
    lines = bpy.data.objects.new('lane_lines', None); link(lines, rt)
    for k in range(12): box(f'lane{k}', (.12, 1.5, .005), (0, k * 3.5, -.185), mat('LaneWhite', 0xf2f2ee, 0, .6), lines)
    clip(lines, 'steer', 'location', [(0, (0, 0, 0)), (4, (0, -7, 0))], linear=True)
    for s in (-1, 1): box(f'door_panel{s}', (.05, .9, .7), (s * .82, .2, .75), Dk, rt)

# ------------------------------------------------------------ desk POV, typing hands ('type')
def pov_desk(rt):
    eye(rt, (0, 0, 1.2))
    Wd = M_oak()
    box('desk', (1.4, .75, .04), (0, .55, .72), Wd, rt)
    box('monitor_stand', (.18, .15, .02), (0, .8, .75), M_steel(), rt)
    cyl('monitor_neck', .02, .25, (0, .83, .75), M_steel(), rt, 12)
    box('monitor', (.62, .03, .36), (0, .84, 1.12), mat('MonCase', 0x1b1d21, .4, .4), rt, bev=.01)
    box('monitor_screen', (.6, .005, .34), (0, .823, 1.12), mat('MonScreen', 0x101820, 0, .2, emit=0x1e3a5a, emit_s=1.2), rt)
    code = bpy.data.objects.new('code_lines', None); link(code, rt)
    rnd = random.Random(4)
    for k in range(12):
        w = rnd.uniform(.08, .4); c = (TEAL, MAG, 0xffc04a, 0xeaf2ff)[k % 4]
        box(f'code{k}', (w, .002, .012), (-.27 + w / 2 + (k % 3) * .02, .82, 1.27 - k * .024), M_glow(f'Code{k % 4}', c, 3), code)
    cur = box('cursor', (.008, .002, .016), (-.0, .819, 1.27 - 11 * .024), M_glow('Cursor', 0xffffff, 6), rt)
    clip(cur, 'type', 'scale', [(0, (1, 1, 1)), (.25, (0, 0, 0)), (.5, (1, 1, 1)), (.75, (0, 0, 0)), (1, (1, 1, 1))])
    kb = box('keyboard', (.42, .14, .02), (0, .4, .75), mat('KbCase', 0xd8dce0, .3, .4), rt, bev=.005)
    for r in range(4):
        for c in range(14):
            box(f'key{r}_{c}', (.024, .024, .008), (-.195 + c * .03, .345 + r * .03, .765), mat('Key', 0xf2f2ee, 0, .5), rt, bev=.002)
    box('spacebar', (.16, .024, .008), (0, .315, .765), mat('Key', 0xf2f2ee, 0, .5), rt, bev=.002)
    for s in (-1, 1):
        hh, hf = hand(f'hand_{"r" if s > 0 else "l"}', rt, (s * .1, .27, .79), (-.15, 0, -s * .15), side=s, scale=1.05)
        for i in range(4): hf[i][0].rotation_euler = (-.5, 0, 0); hf[i][1].rotation_euler = (-.7, 0, 0)
        keys = {}
        for i in range(4):
            ph = (i * .13 + (0 if s > 0 else .07)) % .5
            keys[i] = [(0, -.5, -.7), (ph, -.5, -.7), (ph + .08, -.75, -.8), (ph + .16, -.5, -.7), (1, -.5, -.7)]
        curl(hf, keys, 'type')
    lathe('mug', [(0, 0), (.04, 0), (.042, .1), (.038, .1), (.036, .01), (0, .01)], (.5, .5, .74), mat('MugTeal', TEAL, 0, .3, coat=.6), rt, 24)
    torus('mug_handle', .025, .006, (.545, .5, .79), mat('MugTeal', TEAL, 0, .3, coat=.6), rt, 16, 6, rot=(math.pi / 2, 0, 0))
    for k, c in enumerate((0xffe066, 0xff9ec0, 0x9ee0ff)):
        n = box(f'sticky{k}', (.07, .002, .07), (-.25 + k * .08, .821, 1.36 - (k % 2) * .03), mat(f'Sticky{k}', c, 0, .8), rt)
    box('notebook', (.18, .25, .012), (-.45, .5, .746), mat('Notebook', 0x2a3a6a, 0, .6), rt, bev=.003).rotation_euler = (0, 0, .25)
    cyl('pen', .004, .14, (-.4, .48, .755), mat('Pen', 0x1b1d21, 0, .4), rt, 8, rot=(0, math.pi / 2, .4))
    lp = bpy.data.objects.new('desk_lamp', None); link(lp, rt); lp.location = (-.55, .8, .74)
    cyl('lamp_base', .06, .02, (0, 0, 0), mat('LampWhite', 0xf2f2ee, 0, .4), lp, 24)
    tube('lamp_arm', [Vector((0, 0, .02)), Vector((.05, 0, .3)), Vector((.18, -.05, .4))], .008, mat('LampWhite', 0xf2f2ee, 0, .4), lp, 8)
    cyl('lamp_head', .05, .06, (.2, -.06, .36), mat('LampWhite', 0xf2f2ee, 0, .4), lp, 20, r2=.03)
    sphere('lamp_bulb', .02, (.2, -.06, .36), M_glow('LampWarm', 0xffd49a, 8), lp, 10, 6)
    rest(0)

# ------------------------------------------------------------ bus standing POV: grab handles sway, window city slides ('ride')
def pov_bus(rt):
    eye(rt, (0, 0, 1.6))
    Pl = mat('BusPanel', 0xe8eaec, .1, .5); Pole = mat('PoleYellow', 0xf2c230, .3, .35)
    box('floor', (2.4, 4.0, .05), (0, .8, 0), mat('BusFloor', 0x5a5e64, 0, .8, ntex='concrete_nrm.jpg', nstr=.3), rt)
    box('ceiling', (2.4, 4.0, .05), (0, .8, 2.2), Pl, rt)
    for s in (-1, 1):
        box(f'side_low{s}', (.05, 4.0, .9), (s * 1.2, .8, .45), Pl, rt)
        box(f'window{s}', (.02, 4.0, .9), (s * 1.2, .8, 1.35), mat('BusWindow', 0xeaf2f6, 0, .02, transm=.95, alpha=.15), rt)
        box(f'side_top{s}', (.05, 4.0, .4), (s * 1.2, .8, 2.0), Pl, rt)
        tube(f'rail{s}', [Vector((s * .7, -1.2, 1.95)), Vector((s * .7, 2.8, 1.95))], .02, M_steel(), rt, 8)
        for k in range(5):
            hg = bpy.data.objects.new(f'handle{s}{k}', None); link(hg, rt); hg.location = (s * .7, -.8 + k * .8, 1.95)
            box(f'strap{s}{k}', (.03, .005, .22), (0, 0, -.11), mat('Strap', 0x2b2d30, 0, .6), hg)
            torus(f'ring{s}{k}', .06, .012, (0, 0, -.28), mat('RingTeal', TEAL, 0, .4), hg, 24, 8, rot=(math.pi / 2, 0, 0))
            ph = k * .2
            clip(hg, 'ride', 'rotation_euler', [(0, (0, .0, 0)), (.6 + ph, (.18, 0, 0)), (1.4 + ph, (-.12, 0, 0)), (2.4, (0, 0, 0))])
        # seats
        for k in range(3):
            box(f'seat{s}{k}', (.45, .45, .08), (s * .9, .4 + k * .9, .45), M_fab_seat(), rt, bev=.02)
            box(f'seat_back{s}{k}', (.45, .08, .55), (s * .9, .62 + k * .9, .75), M_fab_seat(), rt, bev=.02)
    for y in (.6, 2.2): cyl(f'pole{y}', .02, 2.15, (.4, y, .05), Pole, rt, 12)
    box('stop_button', (.05, .03, .08), (.43, .6, 1.2), mat('StopRed', 0xd0201a, 0, .4, emit=0xd0201a, emit_s=.6), rt, bev=.01)
    box('led_sign', (.8, .05, .14), (0, 2.75, 2.05), mat('LedBlack', 0x050505, 0, .3), rt)
    text('led_txt', 'NEXT: KURO STN', .055, (0, 2.72, 2.03), M_glow('LedAmber', 0xffa020, 6), rt, .001)
    # passing city outside (scrolls backward)
    city = bpy.data.objects.new('outside', None); link(city, rt)
    rnd = random.Random(5)
    for s in (-1, 1):
        for k in range(14):
            h = rnd.uniform(1.5, 5); w = rnd.uniform(1, 2.2)
            box(f'bldg{s}{k}', (1.2, w, h), (s * 4.0, -6 + k * 2.4, h / 2 - .5), mat(f'Bldg{k % 4}', (0xbfc6ce, 0xd8cfc2, 0x9aa6b2, 0xe8e4dc)[k % 4], 0, .8), city)
    clip(city, 'ride', 'location', [(0, (0, 0, 0)), (2.4, (0, -9.6, 0))], linear=True)

def M_fab_seat(): return mat('BusSeat', 0x2a4a8a, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.6)

# ------------------------------------------------------------ umbrella walk in the rain ('walk': bob + raindrops)
def pov_umbrella(rt):
    eye(rt, (0, 0, 1.6))
    um = bpy.data.objects.new('umbrella', None); link(um, rt); um.location = (.14, .42, 1.02); um.rotation_euler = (.2, 0, 0)
    can = mat('UmbrellaTeal', TEAL, 0, .4, double=True)
    n = 8
    for k in range(n):
        a0 = 2 * math.pi * k / n; a1 = 2 * math.pi * (k + 1) / n
        mesh_obj(f'panel{k}', [(0, 0, .95), (math.cos(a0) * .55, math.sin(a0) * .55, .62), (math.cos(a1) * .55, math.sin(a1) * .55, .62), (math.cos((a0 + a1) / 2) * .5, math.sin((a0 + a1) / 2) * .5, .72)], [(0, 1, 3), (0, 3, 2)], can if k % 2 == 0 else mat('UmbrellaWhite', 0xf2f2ee, 0, .4, double=True), um, smooth=True)
        tube(f'rib{k}', [Vector((0, 0, .93)), Vector((math.cos(a0) * .3, math.sin(a0) * .3, .86)), Vector((math.cos(a0) * .55, math.sin(a0) * .55, .62))], .003, M_steel(), um, 4)
    cyl('shaft', .006, .9, (0, 0, .0), M_steel(), um, 8)
    tube('handle_hook', [Vector((0, 0, 0)), Vector((0, 0, -.08)), Vector((.03, 0, -.12)), Vector((.06, 0, -.09))], .012, mat('HandleWood', 0x6a4a2a, 0, .4), um, 8)
    hh, hf = hand('hand_r', um, (.035, -.035, .05), (0, math.pi / 2, 0), side=1, scale=1.0)
    for i in range(4): hf[i][0].rotation_euler = (-1.3, 0, 0); hf[i][1].rotation_euler = (-1.4, 0, 0)
    clip(um, 'walk', 'location', [(0, (.14, .42, 1.02)), (.35, (.14, .42, .99)), (.7, (.14, .42, 1.02))])
    clip(um, 'walk', 'rotation_euler', [(0, (.2, .04, 0)), (.35, (.2, -.04, 0)), (.7, (.2, .04, 0))])
    box('street', (4, 10, .02), (0, 4, -.0), mat('WetAsphalt', 0xffffff, 0, .3, tex='asphalt_col.jpg', ntex='asphalt_nrm.jpg', nstr=.5, coat=1), rt)
    rnd = random.Random(9)
    D = mat('RainDrop', 0xdfeeff, 0, .1, emit=0xdfeeff, emit_s=.8, alpha=.55)
    for k in range(60):
        x, y = rnd.uniform(-1.8, 1.8), rnd.uniform(.4, 6); z0 = rnd.uniform(.5, 3)
        d = cyl(f'drop{k}', .005, .18, (x, y, z0), D, rt, 4)
        t0 = rnd.uniform(0, .5)
        clip(d, 'walk', 'location', [(0, (x, y, z0)), (.7, (x, y, z0 - 2.8))], linear=True)
    for k in range(10):
        x, y = rnd.uniform(-1, 1), rnd.uniform(.8, 4)
        r = torus(f'ripple{k}', .05, .003, (x, y, .012), mat('Ripple', 0xffffff, 0, .1, alpha=.5), rt, 24, 4)
        t0 = rnd.uniform(0, .5)
        clip(r, 'walk', 'scale', [(0, (.1, .1, 1)), (t0, (.1, .1, 1)), (t0 + .2, (2.2, 2.2, 1)), (.7, (.1, .1, 1))])
    for k in range(6):
        box(f'shop{k}', (1.0, 2.0, 2.5), ((-1) ** k * 2.6, 1 + k * 1.5, 1.25), mat(f'Shop{k % 3}', (0xd8cfc2, 0x9aa6b2, 0xe8e4dc)[k % 3], 0, .8), rt)
        box(f'shop_sign{k}', (.05, 1.4, .3), ((-1) ** k * 2.07, 1 + k * 1.5, 2.2), M_glow(f'ShopSign{k % 3}', (TEAL, MAG, 0xffc04a)[k % 3], 3), rt)

for _f in (pov_phone, pov_car, pov_desk, pov_bus, pov_umbrella): _f.keep_origin = True

ASSETS = {'ka_pov_phone': pov_phone, 'ka_pov_car': pov_car, 'ka_pov_desk': pov_desk, 'ka_pov_bus': pov_bus, 'ka_pov_umbrella': pov_umbrella}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
