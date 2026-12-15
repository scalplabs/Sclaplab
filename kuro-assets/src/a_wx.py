"""Weather & time-of-day pack (pack part 2). Real scale in meters, origin kept, every clip loops seamlessly.
Time of day (sky domes, 100 m radius like ka_sky_day/sunset/night): ka_tod_dawn (low pink sun), ka_tod_bluehour (deep blue
with first stars and a thin moon), ka_tod_overcast (flat grey cloud), ka_tod_storm (dark cloud, 'flash': lightning bolt and
sky flash at 2.1 s and 5.6 s, 8 s loop). Light settings for three.js that match each sky are in presets/time_of_day.json.
Weather: ka_wx_rain_volume (20 x 20 x 10 m rain with splashes on the ground, 'fall' 1.1 s loop), ka_wx_snow_volume
(20 x 20 x 10 m snowfall, 'fall' 10 s loop), ka_wx_wet_street (20 x 20 m wet ground overlay: glossy surface, mirror puddles,
rings spreading where drops land, 'drip' 2 s loop), ka_wx_window_rain (2 x 2.4 m window pane with droplets and drops
running down, 'run' 4 s loop; faces -y)."""
from lm_common import *
from a_light import quad, sky_dome, moon_mesh
from a_set_orbital import gen_boxes, aabb

U = math.pi / 2

# ------------------------------------------------------------------ time of day
def tod_dawn(rt):
    sky_dome(rt, 'sky_dawn.jpg')
    sphere('sun_disc', 3.6, (-30, 94, 3.5), M_glow('DawnSun', 0xffd2a0, 16), rt, 24, 12)
    rest(0)

def tod_bluehour(rt):
    sky_dome(rt, 'sky_bluehour.jpg')
    moon_mesh(rt, 1.6, (35, 80, 30))
    rest(0)

def tod_overcast(rt):
    sky_dome(rt, 'sky_overcast.jpg'); rest(0)

def bolt(name, parent, top, bottom, seed, m, r=.35):
    rnd = random.Random(seed); pts = [Vector(top)]; n = 14
    for i in range(1, n):
        t = i / n; p = Vector(top).lerp(Vector(bottom), t)
        pts.append(p + Vector((rnd.uniform(-5, 5), rnd.uniform(-2, 2), 0)))
    pts.append(Vector(bottom))
    tube(name, [tuple(p) for p in pts], r, m, parent, 6)
    for b in range(3):   # side branches
        i = rnd.randrange(3, n - 3); p0 = pts[i]
        br = [p0]
        for j in range(4): br.append(br[-1] + Vector((rnd.uniform(2, 5) * (1 if b % 2 else -1), rnd.uniform(-1, 1), -rnd.uniform(3, 6))))
        tube(f'{name}_br{b}', [tuple(p) for p in br], r * .5, m, parent, 5)

def tod_storm(rt, T=8.0):
    sky_dome(rt, 'sky_storm.jpg')
    m = M_glow('Lightning', 0xe8eeff, 40)
    flashes = ((2.1, (-25, 80, 60), (-18, 85, 0)), (5.6, (40, 70, 55), (34, 74, 0)))
    for k, (t0, top, bot) in enumerate(flashes):
        b = node(f'bolt{k}', rt)
        bolt(f'bolt{k}_core', b, top, bot, 7 + k, m)
        ks = [(0, OFF), (t0, OFF), (t0 + .03, (1, 1, 1)), (t0 + .09, OFF), (t0 + .14, (1, 1, 1)), (t0 + .22, OFF), (T, OFF)]
        clip(b, 'flash', 'scale', ks)
    # sky flash: an inner shell that lights the clouds for a moment
    sh = node('sky_flash', rt)
    sphere('sky_flash_shell', 92, (0, 0, -4), mat('SkyFlash', 0xc8d2ff, 0, 1, emit=0xc8d2ff, emit_s=1.2, alpha=.35, double=True), sh, 48, 16)
    ks = [(0, OFF), (2.1, OFF), (2.13, (1, 1, 1)), (2.3, OFF), (5.6, OFF), (5.63, (1, 1, 1)), (5.85, OFF), (T, OFF)]
    clip(sh, 'flash', 'scale', ks)
    rest(0)

# ------------------------------------------------------------------ rain / snow
def fall_group(name, rt, H, T, build, dx=0.0):
    """two stacked copies of build(parent, z0) sliding down by H every T seconds: a seamless loop"""
    g = node(name, rt)
    for c in range(2): build(g, c * H, c)
    clip(g, 'fall', 'location', [(0, (0, 0, 0)), (T, (dx, 0, -H))], linear=True)
    return g

def rain_volume(rt, W=20.0, H=10.0, n=900, T=1.1):
    m = mat('RainStreak', 0xdde6f0, 0, 1, emit=0xdde6f0, emit_s=.6, tex='rain_streak.png', tex_alpha=True, double=True)
    rnd = random.Random(21)
    spots = [(rnd.uniform(-W / 2, W / 2), rnd.uniform(-W / 2, W / 2), rnd.uniform(0, H), rnd.uniform(.45, .8)) for _ in range(n)]
    def build(g, z0, c):
        mb = MB()
        for x, y, z, L in spots:
            for a in (0, U):
                ca, sa = math.cos(a), math.sin(a); w = .012
                mb.quad([(x - ca * w, y - sa * w, z0 + z), (x + ca * w, y + sa * w, z0 + z), (x + ca * w + .06, y + sa * w, z0 + z + L), (x - ca * w + .06, y - sa * w, z0 + z + L)])
        o = mb.done(f'rain_streaks{c}', [m], g, uv=0)
        uv = o.data.uv_layers.active or o.data.uv_layers.new(name='UVMap')
        for poly in o.data.polygons:
            for li, u in zip(poly.loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[li].uv = u
    fall_group('rain', rt, H, T, build, dx=-.06 * H / .7)
    # splashes: small rings that spread and vanish, staggered through the loop
    sm = mat('RainSplash', 0xe8eef4, 0, .2, emit=0xe8eef4, emit_s=.4, alpha=.6)
    for k in range(140):
        x, y = rnd.uniform(-W / 2, W / 2), rnd.uniform(-W / 2, W / 2)
        s = node(f'splash{k}', rt, (x, y, .01))
        torus(f'splash_ring{k}', .06, .006, (0, 0, 0), sm, s, 14, 3)
        t0 = rnd.uniform(0, T); d = .35
        keys = []
        for i in range(9):
            t = T * i / 8; u = ((t - t0) % T) / d
            sc = (u * 1.6 + .1) if u < 1 else .001
            keys.append((t, (sc, sc, max(.001, (1 - min(u, 1)) * sc))))
        clip(s, 'fall', 'scale', keys)
    rest(0)

def snow_volume(rt, W=20.0, H=10.0, n=1600, T=10.0):
    m = mat('Snowflake', 0xffffff, 0, .7, emit=0xf4f8ff, emit_s=.5)
    rnd = random.Random(31)
    spots = [(rnd.uniform(-W / 2, W / 2), rnd.uniform(-W / 2, W / 2), rnd.uniform(0, H), rnd.uniform(.012, .028)) for _ in range(n)]
    def build(g, z0, c):
        mb = MB()
        for x, y, z, r in spots:
            mb.box((r, r, r), (x, y, z0 + z), 0, rz=rnd.uniform(0, 3), rx=rnd.uniform(0, 3), ry=rnd.uniform(0, 3))
        mb.done(f'snow_flakes{c}', [m], g, uv=0)
    g = fall_group('snow', rt, H, T, build)
    # sway: the whole fall drifts side to side on top of the fall (a parent node)
    sw = node('snow_sway', rt); g.parent = sw
    clip(sw, 'fall', 'location', [(T * i / 8, (math.sin(i * math.pi / 4) * .5, math.cos(i * math.pi / 4) * .3 - .3, 0)) for i in range(9)])
    rest(0)

# ------------------------------------------------------------------ wet ground
def blob(name, parent, cx, cy, r, seed, m, z):
    rnd = random.Random(seed); n = 24
    rad = [r * (1 + .35 * math.sin(i * 2 * math.pi / n * 2 + seed) + rnd.uniform(-.12, .12)) for i in range(n)]
    vs = [(cx, cy, z)] + [(cx + rad[i] * math.cos(2 * math.pi * i / n) * 1.4, cy + rad[i] * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    fs = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    return mesh_obj(name, vs, fs, m, parent)

def wet_street(rt, W=20.0, T=2.0):
    wet = mat('WetGround', 0x26272b, .0, .32, coat=.6, ntex='asphalt_nrm.jpg', nstr=.6)
    g = box('wet_surface', (W, W, .004), (0, 0, .002), wet, rt); uv_box(g, 3)
    pud = mat('Puddle', 0x08090b, 0, .01, coat=1.0, double=True)
    rnd = random.Random(41); spots = []
    for k in range(14):
        x, y, r = rnd.uniform(-W / 2 + 2, W / 2 - 2), rnd.uniform(-W / 2 + 2, W / 2 - 2), rnd.uniform(.4, 1.3)
        blob(f'puddle{k}', rt, x, y, r, k, pud, .0055); spots.append((x, y, r))
    rm = mat('Ripple', 0xc8ccd2, 0, .05, coat=1, alpha=.5)
    for k in range(40):
        x, y, r = spots[k % len(spots)]
        a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(0, r * .7)
        s = node(f'ripple{k}', rt, (x + math.cos(a) * d * 1.3, y + math.sin(a) * d, .007))
        torus(f'ripple_ring{k}', .1, .004, (0, 0, 0), rm, s, 24, 3)
        t0 = rnd.uniform(0, T); life = .9; keys = []
        for i in range(13):
            t = T * i / 12; u = ((t - t0) % T) / life
            sc = (.1 + u * 2.2) if u < 1 else .001
            keys.append((t, (sc, sc, 1 if u < 1 else .001)))
        clip(s, 'drip', 'scale', keys)
    rest(0)

def window_rain(rt, W=2.0, Hh=2.4, T=4.0):
    glass = mat('RainGlass', 0xb8c8d4, 0, .05, transm=1, alpha=.18, double=True)
    box('wr_glass', (W, .01, Hh), (0, 0, Hh / 2), glass, rt)
    frame_m = mat('WrFrame', 0x2a2c30, .3, .5)
    for s in (-1, 1):
        box(f'wr_jamb{s}', (.08, .1, Hh + .16), (s * (W / 2 + .04), 0, Hh / 2), frame_m, rt)
        box(f'wr_rail{s}', (W + .16, .1, .08), (0, 0, Hh / 2 + s * (Hh / 2 + .04)), frame_m, rt)
    drop = mat('WaterDrop', 0xdfe8f0, 0, .0, transm=1, ior=1.33, coat=1)
    rnd = random.Random(51); mb = MB()
    for k in range(420):
        r = rnd.uniform(.003, .009)
        mb.cyl(r, .003, (rnd.uniform(-W / 2 + .03, W / 2 - .03), -.008, rnd.uniform(.03, Hh - .03)), 0, 8, axis='y')
    mb.done('wr_droplets', [drop], rt, uv=0)
    # running drops: each slides down its own wiggly path and leaves a trail, then restarts at the top
    for k in range(12):
        x0 = -W / 2 + .1 + (W - .2) * (k + rnd.uniform(.2, .8)) / 12
        path = [(x0 + math.sin(i * .9 + k) * .025, Hh - .05 - (Hh - .1) * i / 10) for i in range(11)]
        tube(f'wr_trail{k}', [(px, -.007, pz) for px, pz in path], .0025, drop, rt, 5)
        d = node(f'wr_run{k}', rt)
        sphere(f'wr_drop{k}', .011, (0, 0, 0), drop, d, 10, 6, (1, .4, 1.3))
        ph = rnd.uniform(0, T); keys = []
        for i in range(13):
            t = T * i / 12; u = ((t + ph) % T) / T
            j = min(9.999, u * 10); a = int(j); f = j - a
            px = path[a][0] * (1 - f) + path[a + 1][0] * f; pz = path[a][1] * (1 - f) + path[a + 1][1] * f
            keys.append((t, (px, -.012, pz)))
        clip(d, 'run', 'location', keys, linear=True)
    rest(0)

ASSETS = {'ka_tod_dawn': tod_dawn, 'ka_tod_bluehour': tod_bluehour, 'ka_tod_overcast': tod_overcast, 'ka_tod_storm': tod_storm,
          'ka_wx_rain_volume': rain_volume, 'ka_wx_snow_volume': snow_volume, 'ka_wx_wet_street': wet_street, 'ka_wx_window_rain': window_rain}
for _f in ASSETS.values(): _f.keep_origin = True
if __name__ == '__main__': run(ASSETS)
