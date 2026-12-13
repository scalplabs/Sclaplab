"""Batch 10: light & atmosphere pieces (emissive fixtures, beams, fog, dust, skies, weather).  run: python3 a_light.py [name ...]
Emissive parts glow with three.js bloom (UnrealBloomPass). Transparent cards use alpha-blended PNG textures.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furn import *
from mathutils import noise as nz

TEAL, MAG = 0x15aba4, 0xdb078f
def M_glow(name, col, s=6.0): return mat(name, col, 0, .4, emit=col, emit_s=s)
def M_card(name, tex, col=0xffffff, s=1.5): return mat(name, col, 0, 1, emit=col, emit_s=s, tex=tex, tex_alpha=True, double=True)
def M_iron(): return mat('CastIron', 0x22252a, .7, .45)

def quad(name, w, h, m, parent, loc=(0, 0, 0), rot=(0, 0, 0), base=False):
    z0 = 0 if base else -h / 2
    o = mesh_obj(name, [(-w / 2, 0, z0), (w / 2, 0, z0), (w / 2, 0, z0 + h), (-w / 2, 0, z0 + h)], [(0, 1, 2, 3)], m, parent)
    uv_plane(o, 'y'); o.location = loc; o.rotation_euler = rot
    return o

def glow_sprite(name, r, col, parent, loc, s=1.2):
    """billboard-ish glow: two crossed quads with a soft round alpha texture"""
    m = M_card('Glow' + hex(col), 'glow_round.png', col, s)
    g = bpy.data.objects.new(name, None); link(g, parent); g.location = loc
    for k in range(3): quad(f'{name}_{k}', r * 2, r * 2, m, g, rot=(0, 0, k * math.pi / 3))
    return g

# ------------------------------------------------------------ neon sign (clip 'flicker')
def neon_sign(rt):
    board = mat('NeonBoard', 0x15161a, .2, .5)
    box('backing', (1.5, .04, .62), (0, .03, .31), board, rt, bev=.01)
    for x in (-.65, .65):
        for z in (.06, .56): cyl(f'bolt{x}{z}', .012, .02, (x, .0, z), M_steel(), rt, 12, rot=(math.pi / 2, 0, 0))
    t = text('neon_text', 'OPEN', .34, (0, -.02, .19), M_glow('NeonMag', MAG, 10), rt, depth=.012)
    t2 = text('neon_text_glow', 'OPEN', .34, (0, -.01, .19), mat('NeonHalo', MAG, 0, 1, emit=MAG, emit_s=2, alpha=.25), rt, depth=.03)
    t2.scale = (1.04, 1, 1.06)
    fr = MB()
    for (w, h, z) in ((1.36, .025, .05), (1.36, .025, .52)): fr.box((w, .025, h), (0, -.02, z), 0)
    for x in (-.68, .68): fr.box((.025, .025, .47), (x, -.02, .285), 0)
    fr.done('neon_frame', [M_glow('NeonTeal', TEAL, 8)], rt, uv=0)
    tube('cable', bezier_pts([Vector((.6, .05, .0)), Vector((.7, .08, -.15)), Vector((.8, .1, -.3)), Vector((.85, .1, -.4))], 12), .008, board, rt, 8)
    for o in (t, t2):
        clip(o, 'flicker', 'scale', [(0, tuple(o.scale)), (.1, (0, 0, 0)), (.15, tuple(o.scale)), (.5, tuple(o.scale)), (.55, (0, 0, 0)), (.6, tuple(o.scale)), (2.0, tuple(o.scale))])

# ------------------------------------------------------------ string lights (catenary, clip 'twinkle')
def string_lights(rt):
    L, sag, n = 6.0, .6, 24
    wire = mat('Wire', 0x1a1a1a, 0, .6)
    pts = [Vector((-L / 2 + L * k / 60, 0, 2.5 - sag * (1 - ((k / 60) * 2 - 1) ** 2))) for k in range(61)]
    tube('wire', pts, .004, wire, rt, 6)
    for s in (-1, 1): cyl(f'pole{s}', .04, 2.6, (s * L / 2, 0, 0), M_dark_wood(), rt, 12)
    cols = [0xffd08a, 0xffe2b0, 0xffc070]
    for k in range(n):
        t = (k + .5) / n; x = -L / 2 + L * t; z = 2.5 - sag * (1 - (t * 2 - 1) ** 2)
        b = bpy.data.objects.new(f'bulb{k}', None); link(b, rt); b.location = (x, 0, z)
        cyl(f'socket{k}', .012, .03, (0, 0, -.03), wire, b, 12)
        sphere(f'glass{k}', .028, (0, 0, -.06), M_glow('BulbWarm' + str(k % 3), cols[k % 3], 9), b, 16, 10, (1, 1, 1.25))
        glow_sprite(f'glow{k}', .13, cols[k % 3], b, (0, 0, -.06), .8)
        ph = (k * .37) % 1
        clip(b, 'twinkle', 'scale', [(0, (1, 1, 1)), (ph * 1.5 + .1, (.75, .75, .75)), (ph * 1.5 + .3, (1, 1, 1)), (2.0, (1, 1, 1))])

# ------------------------------------------------------------ candle cluster (flames flicker)
def candles(rt):
    wax = mat('Wax', 0xf3ead6, 0, .45, coat=.2)
    tray = lathe('tray', [(0, 0), (.16, 0), (.17, .015), (.16, .018), (0, .012)], (0, 0, 0), mat('Brass', 0xc8a050, 1, .3), rt, 48)
    rnd = random.Random(4)
    for i, (x, y, h, r) in enumerate(((-.05, .02, .22, .035), (.05, -.02, .15, .032), (.0, -.07, .1, .03))):
        c = cyl(f'candle{i}', r, h, (x, y, .015), wax, rt, 32)
        lathe(f'melt{i}', [(0, h), (r * .95, h), (r, h - .005), (r * 1.02, h - .02)], (x, y, .015), wax, rt, 32, close_top=False)
        for k in range(4):
            a = rnd.uniform(0, 6.28); dl = rnd.uniform(.02, .07)
            tube(f'drip{i}{k}', [Vector((x + math.cos(a) * r * 1.01, y + math.sin(a) * r * 1.01, .015 + h - .005)), Vector((x + math.cos(a) * r * 1.03, y + math.sin(a) * r * 1.03, .015 + h - dl))], .004, wax, rt, 8)
        cyl(f'wick{i}', .0015, .012, (x, y, .015 + h), mat('Wick', 0x1a1410, 0, .8), rt, 6)
        fp = bpy.data.objects.new(f'flame{i}', None); link(fp, rt); fp.location = (x, y, .015 + h + .008)
        lathe(f'flame_core{i}', [(0, 0), (.006, .004), (.007, .014), (0, .035)], (0, 0, 0), M_glow('FlameCore', 0xffe9a8, 14), fp, 16)
        lathe(f'flame_outer{i}', [(0, -.003), (.01, .004), (.011, .018), (0, .05)], (0, 0, 0), mat('FlameOuter', 0xff8a2a, 0, .5, emit=0xff7a1a, emit_s=6, alpha=.5), fp, 16)
        glow_sprite(f'glow{i}', .09, 0xffb050, fp, (0, 0, .02), .6)
        clip(fp, 'flicker', 'scale', [(0, (1, 1, 1)), (.12 + i * .03, (.9, .9, 1.15)), (.3, (1.05, 1.05, .9)), (.45, (.95, .95, 1.1)), (.6, (1, 1, 1))])
        clip(fp, 'flicker', 'rotation_euler', [(0, (0, 0, 0)), (.2, (.08, .04, 0)), (.4, (-.05, -.06, 0)), (.6, (0, 0, 0))])

# ------------------------------------------------------------ vintage street lamp (detailed cast iron)
def street_lamp_vintage(rt):
    I = M_iron()
    lathe('base', [(0, 0), (.22, 0), (.22, .05), (.17, .08), (.15, .3), (.11, .34), (.1, .5), (.0, .5)], (0, 0, 0), I, rt, 48)
    for k in range(8):
        a = k * math.pi / 4
        box(f'flute{k}', (.012, .012, .2), (math.cos(a) * .155, math.sin(a) * .155, .19), I, rt, rot=(0, 0, a))
    lathe('post', [(.075, 0), (.06, .3), (.05, 2.4), (.065, 2.45), (.065, 2.5)], (0, 0, .5), I, rt, 32, close_top=False, close_bot=False)
    for z in (.9, 2.0): torus(f'ring{z}', .06, .012, (0, 0, z), I, rt, 32, 8)
    for s in (-1, 1):
        tube(f'scroll{s}', bezier_pts([Vector((0, 0, 2.7)), Vector((s * .25, 0, 2.75)), Vector((s * .3, 0, 2.95)), Vector((s * .15, 0, 2.95))], 16), .015, I, rt, 8)
    lathe('collar', [(0, 0), (.09, 0), (.12, .06), (.12, .08), (0, .08)], (0, 0, 3.0), I, rt, 32)
    # lantern head: tapered glass box with frame and roof
    hb = .14; ht = .2; H = .45; z0 = 3.08
    g = MB()
    for k in range(4):
        a = k * math.pi / 2
        c0 = Vector((math.cos(a) * hb, math.sin(a) * hb, z0)); c1 = Vector((math.cos(a) * ht, math.sin(a) * ht, z0 + H))
        nx_ = Vector((math.cos(a + math.pi / 2), math.sin(a + math.pi / 2), 0))
        p = [c0 - nx_ * hb, c0 + nx_ * hb, c1 + nx_ * ht, c1 - nx_ * ht]
        g.quad([tuple(v) for v in p], 0)
    gl = g.done('lantern_glass', [mat('LanternGlass', 0xfff1d6, 0, .1, emit=0xffd49a, emit_s=4, alpha=.75, double=True)], rt, uv=0)
    fr = MB()
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        r0 = hb * math.sqrt(2); r1 = ht * math.sqrt(2)
        fr.box((.018, .018, H + .02), ((math.cos(a) * (r0 + r1) / 2), (math.sin(a) * (r0 + r1) / 2), z0 + H / 2), 0, ry=0, rz=a)
    fr.done('lantern_frame', [I], rt, uv=0)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        tube(f'post_edge{k}', [Vector((math.cos(a) * hb * 1.41, math.sin(a) * hb * 1.41, z0)), Vector((math.cos(a) * ht * 1.41, math.sin(a) * ht * 1.41, z0 + H))], .01, I, rt, 6)
    lathe('roof', [(0, 0), (.32, 0), (.3, .03), (.12, .2), (.05, .26), (.06, .29), (0, .36)], (0, 0, z0 + H), I, rt, 4, smooth=False).rotation_euler = (0, 0, math.pi / 4)
    sphere('finial', .03, (0, 0, z0 + H + .38), I, rt, 16, 8)
    sphere('bulb', .06, (0, 0, z0 + .2), M_glow('LampBulb', 0xffe0a8, 12), rt, 24, 12, (1, 1, 1.4))
    glow_sprite('glow', .7, 0xffd49a, rt, (0, 0, z0 + .22), .7)

# ------------------------------------------------------------ god-ray beam (cone of light)
def light_beam(rt):
    m = M_card('Beam', 'beam_grad.png', 0xfff3d6, 1.3)
    L = 6.0
    for k in range(6):
        quad(f'beam_card{k}', 1.6, L, m, rt, (0, 0, 0), (0, 0, k * math.pi / 6), base=True)
    # cards are tapered: scale the bottom wider by editing verts
    for o in rt.children:
        for v in o.data.vertices:
            if v.co.z < .01: v.co.x *= 1.6
            else: v.co.x *= .35
    rt_tilt = rt
    sphere('source', .08, (0, 0, L), M_glow('BeamSource', 0xfff3d6, 20), rt, 16, 8)

def window_light_shafts(rt):
    m = M_card('Shaft', 'beam_grad.png', 0xfff0d0, 1.0)
    frame = MB()
    W, H = 2.0, 1.6
    window(frame, 'x', 0, 0, W, 1.0, H, 0, 1, t=.1)
    frame.done('window', [mat('WindowSkyGlow', 0xfff7e6, 0, .4, emit=0xfff7e6, emit_s=3), M_fw()], rt, uv=0)
    for k in range(4):
        x = -W / 2 + W * (k + .5) / 4
        s = quad(f'shaft{k}', W / 4 * 1.0, 3.14, m, rt, (x, -.05, 1.0 + H / 2), (math.radians(-55), 0, 0), base=False)
        for v in s.data.vertices:
            v.co.z -= 1.57
        s.location = (x, -.06, 1.8)
    # floor light patch
    patch = mesh_obj('floor_patch', [(-W / 2, -3.2, .005), (W / 2, -3.2, .005), (W / 2 * .95, -1.4, .005), (-W / 2 * .95, -1.4, .005)], [(0, 1, 2, 3)], mat('LightPatch', 0xfff0d0, 0, 1, emit=0xfff0d0, emit_s=.8, alpha=.35, double=True), rt)

# ------------------------------------------------------------ dust motes (clip 'drift', loops)
def dust_particles(rt):
    m = M_glow('Dust', 0xfff6e0, 2.5)
    rnd = random.Random(9)
    for g in range(2):
        grp = bpy.data.objects.new(f'dust{g}', None); link(grp, rt)
        mb = MB()
        for k in range(220):
            mb.cyl(.0025 + rnd.random() * .003, .001, (rnd.uniform(-1.5, 1.5), rnd.uniform(-1.5, 1.5), rnd.uniform(0, 2.5)), 0, n=6)
        d = mb.done(f'motes{g}', [m], grp, uv=0)
        ph = g * .5
        clip(grp, 'drift', 'location', [(0, (0, 0, 0)), (4, (.15 * (1 - 2 * g), .1, .25)), (8, (0, 0, 0))])
        clip(grp, 'drift', 'rotation_euler', [(0, (0, 0, 0)), (8, (0, 0, .4 * (1 - 2 * g)))], linear=True)

def fireflies(rt):
    rnd = random.Random(2)
    for k in range(30):
        f = bpy.data.objects.new(f'firefly{k}', None); link(f, rt)
        p0 = Vector((rnd.uniform(-2, 2), rnd.uniform(-2, 2), rnd.uniform(.3, 1.8)))
        f.location = p0
        sphere(f'fly{k}', .008, (0, 0, 0), M_glow('Firefly', 0xd8ff6a, 10), f, 8, 6)
        glow_sprite(f'fglow{k}', .06, 0xd8ff6a, f, (0, 0, 0), 1.0)
        keys = [(t * .75, tuple(p0 + Vector((math.sin(t * 1.3 + k) * .3, math.cos(t * .9 + k) * .3, math.sin(t * 2 + k) * .12)))) for t in range(9)]
        keys[-1] = (6.0, tuple(p0))
        clip(f, 'float', 'location', keys)
        clip(f, 'float', 'scale', [(0, (1, 1, 1)), (rnd.uniform(.5, 2.5), (.1, .1, .1)), (3.5, (1, 1, 1)), (6, (1, 1, 1))])

# ------------------------------------------------------------ fog cards (low ground fog, clip 'drift')
def fog_cards(rt):
    m = M_card('Fog', 'fog_card.png', 0xe8ecf0, .25)
    rnd = random.Random(5)
    for k in range(8):
        f = quad(f'fog{k}', rnd.uniform(4, 7), rnd.uniform(1.2, 2.2), m, rt, (rnd.uniform(-3, 3), rnd.uniform(-3, 3), rnd.uniform(.4, .9)), (0, 0, rnd.uniform(-.5, .5)))
        clip(f, 'drift', 'location', [(0, tuple(f.location)), (10, (f.location.x + rnd.uniform(.5, 1.2), f.location.y, f.location.z)), (20, tuple(f.location))])
    for k in range(4):
        f = quad(f'fog_flat{k}', 6, 6, m, rt, (rnd.uniform(-2, 2), rnd.uniform(-2, 2), .1 + k * .05), (math.pi / 2, 0, rnd.uniform(0, 3)))

# ------------------------------------------------------------ sky domes (inside-facing hemisphere, emissive gradient; 100 m radius)
def sky_dome(rt, tex, R=100.0, extra=None):
    bm = bmesh.new(); nu, nv = 64, 24
    vs = [[bm.verts.new((math.cos(2 * math.pi * i / nu) * math.cos(math.pi / 2 * j / nv) * R, math.sin(2 * math.pi * i / nu) * math.cos(math.pi / 2 * j / nv) * R, math.sin(math.pi / 2 * j / nv) * R - R * .05)) for j in range(nv + 1)] for i in range(nu + 1)]
    faces = []
    for i in range(nu):
        for j in range(nv): faces.append(bm.faces.new([vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j]]))   # winding -> faces point inward
    uv = bm.loops.layers.uv.new()
    for f in faces:
        for l in f.loops:
            co = l.vert.co; el = math.asin(max(-1, min(1, (co.z + R * .05) / R))) / (math.pi / 2)
            az = (math.atan2(co.y, co.x) / (2 * math.pi)) % 1
            l[uv].uv = (az, max(0, el))
    ob = from_bm('sky', bm, mat('Sky_' + tex, 0x000000, 0, 1, emit=0xffffff, emit_s=1.0, tex=tex, emit_tex=True, double=True), rt)
    shade(ob, True, 80)
    return ob

def sky_day(rt):
    sky_dome(rt, 'sky_day.jpg')
    sphere('sun_disc', 3.0, (40, 60, 55), M_glow('SunDisc', 0xfff6d8, 20), rt, 24, 12)

def sky_sunset(rt):
    sky_dome(rt, 'sky_sunset.jpg')
    sphere('sun_disc', 4.0, (0, 92, 4), M_glow('SunsetDisc', 0xffb050, 18), rt, 24, 12)

def sky_night(rt):
    sky_dome(rt, 'sky_night.jpg')
    m = moon_mesh(rt, 3.0, (-30, 70, 45))

def moon_mesh(parent, r, loc):
    mo = sphere('moon', r, loc, mat('MoonSurface', 0xcfcbc0, 0, .9, emit=0xb8b4aa, emit_s=.35), parent, 160, 80)
    rnd = random.Random(1)
    craters = [(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized(), rnd.uniform(.1, .35)) for _ in range(26)]
    def f(co):
        n = co.normalized(); d = 0
        for c, s in craters:
            a = n.angle(c)
            if a < s: d -= .05 * (1 - (a / s) ** 2) ** 1.5
            elif a < s * 1.3: d += .015 * math.sin(math.pi * (a - s) / (s * .3))
        return co * (1 + d + .01 * nz.noise(co * 4 / r))
    for v in mo.data.vertices: v.co = f(v.co)
    shade(mo, True, 80)
    return mo

def moon(rt):
    moon_mesh(rt, .5, (0, 0, .5))
    glow_sprite('halo', 1.1, 0xdcd8ff, rt, (0, 0, .5), .5)

def sun(rt):
    sphere('sun_core', .5, (0, 0, .5), M_glow('SunCore', 0xfff2c0, 15), rt, 48, 24)
    glow_sprite('corona', 1.4, 0xffc860, rt, (0, 0, .5), 1.2)
    rays = bpy.data.objects.new('rays', None); link(rays, rt); rays.location = (0, 0, .5)
    for k in range(12):
        a = k * math.pi / 6
        lathe(f'ray{k}', [(0, 0), (.08, 0), (0, .45)], (math.cos(a) * .6, 0, math.sin(a) * .6), M_glow('SunRay', 0xffd060, 8), rays, 12).rotation_euler = (0, math.pi / 2 - a, 0)
    clip(rays, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (12, (0, 2 * math.pi, 0))], linear=True)

# ------------------------------------------------------------ clouds (soft blob clusters, clip 'drift')
def clouds(rt):
    m = mat('CloudWhite', 0xffffff, 0, .95, emit=0xf4f6fa, emit_s=.25)
    rnd = random.Random(6)
    for c in range(4):
        grp = bpy.data.objects.new(f'cloud{c}', None); link(grp, rt); grp.location = (c * 3.2 - 4.8, rnd.uniform(-1, 1), rnd.uniform(1.5, 3))
        for k in range(14):
            x = rnd.uniform(-1.1, 1.1); r = .55 - abs(x) * .25 + rnd.uniform(-.1, .1)
            s = sphere(f'puff{c}_{k}', r, (x, rnd.uniform(-.3, .3), max(0, r * .5 + rnd.uniform(-.1, .25))), m, grp, 24, 12, (1, .8, .75))
            for v in s.data.vertices: v.co *= 1 + .12 * nz.noise(v.co * 3 + Vector((c, k, 0)))
            shade(s, True, 80)
        box(f'flat{c}', (2.6, .9, .2), (0, 0, .05), m, grp, bev=.1, seg=4)
        clip(grp, 'drift', 'location', [(0, tuple(grp.location)), (20, (grp.location.x + 2.0, grp.location.y, grp.location.z))], linear=True)

# ------------------------------------------------------------ rain / snow (looping fall)
def rain(rt):
    m = mat('RainStreak', 0xcfe2f2, 0, .1, emit=0xcfe2f2, emit_s=.6, alpha=.45, double=True)
    rnd = random.Random(3)
    for g in range(2):
        grp = bpy.data.objects.new(f'rain{g}', None); link(grp, rt)
        mb = MB()
        for k in range(500): mb.box((.004, .004, .25), (rnd.uniform(-3, 3), rnd.uniform(-3, 3), rnd.uniform(0, 4)), 0, ry=.08)
        mb.done(f'streaks{g}', [m], grp, uv=0)
        clip(grp, 'fall', 'location', [(0, (0, 0, 4 * g)), (1.0, (.3, 0, 4 * g - 4))], linear=True)
    sp = MB()
    for k in range(60): sp.cyl(rnd.uniform(.02, .05), .002, (rnd.uniform(-3, 3), rnd.uniform(-3, 3), .002), 0, n=12)
    sp.done('splashes', [mat('Puddle', 0xb0c4d4, .2, .05, alpha=.5)], rt, uv=0)

def snow(rt):
    m = mat('SnowFlake', 0xffffff, 0, .5, emit=0xffffff, emit_s=.6)
    rnd = random.Random(4)
    for g in range(2):
        grp = bpy.data.objects.new(f'snow{g}', None); link(grp, rt)
        mb = MB()
        for k in range(400):
            r = rnd.uniform(.006, .016)
            mb.cyl(r, .002, (rnd.uniform(-3, 3), rnd.uniform(-3, 3), rnd.uniform(0, 4)), 0, n=6)
        mb.done(f'flakes{g}', [m], grp, uv=0)
        clip(grp, 'fall', 'location', [(0, (0, 0, 4 * g)), (4.0, (.2, .1, 4 * g - 4)), (8.0, (0, 0, 4 * g - 8))], linear=True)
    sn = box('snow_ground', (6, 6, .04), (0, 0, .02), mat('SnowGround', 0xf4f7fa, 0, .7), rt, bev=.02)

# ------------------------------------------------------------ stage spotlight on stand with beam
def spotlight_stand(rt):
    I = mat('SpotBlack', 0x1a1a1c, .5, .45)
    for k in range(3):
        a = k * 2 * math.pi / 3
        tube(f'leg{k}', [Vector((0, 0, .9)), Vector((math.cos(a) * .55, math.sin(a) * .55, 0))], .015, I, rt, 8)
    cyl('mast', .02, 1.0, (0, 0, .85), I, rt, 12)
    yoke = bpy.data.objects.new('yoke', None); link(yoke, rt); yoke.location = (0, 0, 1.9)
    tube('yoke_u', [Vector((-.17, 0, .0)), Vector((-.17, 0, -.12)), Vector((.17, 0, -.12)), Vector((.17, 0, 0))], .012, I, yoke, 8)
    head = bpy.data.objects.new('head', None); link(head, yoke); head.rotation_euler = (math.radians(35), 0, 0)
    cyl('can', .14, .42, (0, .15, 0), I, head, 32, rot=(math.pi / 2, 0, 0))
    for k in range(6): torus(f'fin{k}', .145, .006, (0, .1 - k * .05, 0), I, head, 32, 6, rot=(math.pi / 2, 0, 0))
    cyl('lens', .12, .01, (0, -.271, 0), M_glow('SpotLens', 0xfff4dc, 16), head, 32, rot=(math.pi / 2, 0, 0))
    for s in (-1, 1): box(f'barn{s}', (.02, .12, .26), (s * .15, -.32, 0), I, head, rot=(0, 0, -s * .5))
    bm_ = M_card('SpotBeam', 'beam_grad.png', 0xfff4dc, 1.1)
    L = 4.0
    for k in range(4):
        a = k * math.pi / 4; c, sn = math.cos(a), math.sin(a)
        def P(w, y): return (w * c, y, w * sn)
        q = mesh_obj(f'beam{k}', [P(-.12, -.27), P(.12, -.27), P(.9, -.27 - L), P(-.9, -.27 - L)], [(0, 1, 2, 3)], bm_, head)
        uvl = q.data.uv_layers.new()
        for li, uvv in zip(range(4), ((0, 1), (1, 1), (1, 0), (0, 0))): uvl.data[li].uv = uvv
    clip(yoke, 'pan', 'rotation_euler', [(0, (0, 0, -.5)), (2, (0, 0, .5)), (4, (0, 0, -.5))])

def ring_light(rt):
    I = mat('SpotBlack', 0x1a1a1c, .5, .45)
    for k in range(3):
        a = k * 2 * math.pi / 3
        tube(f'leg{k}', [Vector((0, 0, .7)), Vector((math.cos(a) * .4, math.sin(a) * .4, 0))], .012, I, rt, 8)
    cyl('mast', .016, .9, (0, 0, .65), I, rt, 12)
    cyl('mast2', .012, .3, (0, 0, 1.5), mat('Chrome', 0xd0d4d8, 1, .2), rt, 12)
    torus('ring_housing', .23, .035, (0, 0, 1.95), mat('RingWhite', 0xf2f2f2, 0, .3), rt, 64, 16, rot=(math.pi / 2, 0, 0))
    torus('ring_led', .23, .022, (0, -.025, 1.95), M_glow('RingLED', 0xffffff, 10), rt, 64, 12, rot=(math.pi / 2, 0, 0))
    box('phone_holder', (.08, .02, .15), (0, -.01, 1.95), I, rt, bev=.005)
    box('phone', (.075, .008, .155), (0, -.025, 1.95), mat('PhoneBlack', 0x111214, .3, .3), rt, bev=.006)

# ------------------------------------------------------------ campfire (detailed)
def campfire(rt):
    rnd = random.Random(7)
    S = mat('FireStone', 0x7b756d, 0, .9, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=1.2)
    for k in range(12):
        a = k / 12 * 2 * math.pi
        s = sphere(f'stone{k}', rnd.uniform(.09, .13), (math.cos(a) * .48, math.sin(a) * .48, .05), S, rt, 16, 10, (1.2, 1, .7))
        for v in s.data.vertices: v.co *= 1 + .18 * nz.noise(v.co * 14 + Vector((k, 0, 0)))
        s.rotation_euler = (0, 0, a)
    cyl('ash', .38, .02, (0, 0, 0), mat('Ash', 0x2a2522, 0, 1), rt, 32)
    Lg = mat('LogBark', 0x4a3424, 0, .85, tex='wood_dark_col.jpg', ntex='wood_dark_nrm.jpg', nstr=.8)
    for k in range(6):
        a = k * math.pi / 3 + .2
        l = cyl(f'log{k}', .05, .62, (math.cos(a) * .3, math.sin(a) * .3, .02), Lg, rt, 12)
        l.rotation_euler = (0, -1.05, a); l.location = (math.cos(a) * .32, math.sin(a) * .32, .03)
        cyl(f'log_end{k}', .045, .005, (0, 0, .62), mat('LogEnd', 0xb88a5a, 0, .8), l, 12)
    em = MB()
    for k in range(40): em.box((.02, .02, .015), (rnd.uniform(-.2, .2), rnd.uniform(-.2, .2), .02), 0, rz=rnd.uniform(0, 3))
    em.done('embers', [M_glow('Ember', 0xff5a14, 6)], rt, uv=0)
    fire = bpy.data.objects.new('fire', None); link(fire, rt); fire.location = (0, 0, .08)
    for k in range(7):
        a = k / 7 * 2 * math.pi; r = .08 if k else 0
        s = rnd.uniform(.6, 1.0) if k else 1.25
        f = lathe(f'flame{k}', [(0, 0), (.09 * s, .04), (.08 * s, .2 * s), (.04 * s, .42 * s), (0, .6 * s)], (math.cos(a) * r, math.sin(a) * r, 0), mat('Flame', 0xff8a2a, 0, .5, emit=0xff7a1a, emit_s=8, alpha=.85), fire, 16)
        inner = lathe(f'flame_core{k}', [(0, 0), (.05 * s, .03), (.04 * s, .14 * s), (0, .32 * s)], (math.cos(a) * r, math.sin(a) * r, 0), M_glow('FlameCore', 0xffe9a8, 14), fire, 12)
        for o in (f, inner):
            clip(o, 'flicker', 'scale', [(0, (1, 1, 1)), (.15 + k * .03, (.9, .9, 1.2)), (.35, (1.08, 1.08, .85)), (.55, (.95, .95, 1.12)), (.8, (1, 1, 1))])
    glow_sprite('glow', .9, 0xff9a40, rt, (0, 0, .4), .8)
    sp = bpy.data.objects.new('sparks', None); link(sp, rt)
    for k in range(10):
        s = sphere(f'spark{k}', .006, (rnd.uniform(-.1, .1), rnd.uniform(-.1, .1), .3), M_glow('Spark', 0xffb040, 12), sp, 6, 4)
        clip(s, 'flicker', 'location', [(0, tuple(s.location)), (.8, (s.location.x + rnd.uniform(-.2, .2), s.location.y + rnd.uniform(-.2, .2), 1.4 + rnd.uniform(0, .5)))])

def lightning_bolt(rt):
    pts = [(.05, 1.6), (.35, 1.6), (.2, 1.0), (.4, 1.0), (0, 0), (.12, .7), (-.05, .7)]
    b = extrude_shape('bolt', pts, .08, M_glow('Lightning', 0xfff36a, 6), rt, bev=.01)
    b2 = extrude_shape('bolt_glow', pts, .16, mat('LightningHalo', 0xfff36a, 0, 1, emit=0xfff36a, emit_s=1.5, alpha=.25), rt)
    b2.scale = (1.12, 1, 1.05); b2.location = (-.02, 0, -.03)
    for o in (b, b2):
        s1 = tuple(o.scale)
        clip(o, 'strike', 'scale', [(0, (0, 0, 0)), (.05, s1), (.15, (0, 0, 0)), (.2, s1), (.6, s1), (.8, (0, 0, 0))])
    rest(.6)

def rainbow(rt):
    cols = [0xe53935, 0xfb8c00, 0xfdd835, 0x43a047, 0x1e88e5, 0x3949ab, 0x8e24aa]
    for k, c in enumerate(cols):
        torus(f'band{k}', 3.0 - k * .14, .07, (0, 0, 0), mat(f'Rainbow{k}', c, 0, .5, emit=c, emit_s=1.2, alpha=.85), rt, 96, 8, rot=(math.pi / 2, 0, 0), arc=math.pi, a0=0)
    for s in (-1, 1):
        cl = bpy.data.objects.new(f'cloud{s}', None); link(cl, rt); cl.location = (s * 2.6, 0, 0)
        for k in range(6):
            sphere(f'puff{s}{k}', .35 - k * .03, (s * (k - 2.5) * .18, 0, .1 + (k % 2) * .12), mat('CloudWhite', 0xffffff, 0, .95, emit=0xf4f6fa, emit_s=.25), cl, 24, 12)

for _f in (sky_day, sky_sunset, sky_night): _f.keep_origin = True

ASSETS = {'ka_neon_sign': neon_sign, 'ka_string_lights': string_lights, 'ka_candles': candles, 'ka_street_lamp_vintage': street_lamp_vintage,
          'ka_light_beam': light_beam, 'ka_window_light_shafts': window_light_shafts, 'ka_dust_particles': dust_particles, 'ka_fireflies': fireflies,
          'ka_fog_cards': fog_cards, 'ka_sky_day': sky_day, 'ka_sky_sunset': sky_sunset, 'ka_sky_night': sky_night, 'ka_moon': moon, 'ka_sun': sun,
          'ka_clouds': clouds, 'ka_rain': rain, 'ka_snow': snow, 'ka_spotlight_stand': spotlight_stand, 'ka_ring_light': ring_light,
          'ka_campfire': campfire, 'ka_lightning_bolt': lightning_bolt, 'ka_rainbow': rainbow}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
