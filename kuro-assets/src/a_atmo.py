"""Atmosphere and background-motion pack: drop-in pieces that add depth and life to any set (no characters).
Atmosphere: ka_atmo_haze_room (20 x 20 x 5 m soft haze, 'drift'), ka_atmo_god_rays (window light shafts with dust
in the beam, 'drift', 'shimmer'), ka_atmo_dust_room (12 x 12 x 4 m floating dust, 'drift'), ka_atmo_ground_mist
(40 x 40 m low outdoor mist, 'drift'), ka_atmo_spot_cone (visible downlight beam for ceilings).
Background motion: ka_bg_traffic_lane (80 m two-lane street, cars with head/tail lights, 'traffic' 16 s loop),
ka_bg_curtain_breeze (sheer curtain billowing, 'breeze' 4 s loop), ka_bg_cup_steam (mug with rising steam, 'steam'
3 s loop), ka_bg_failing_sign (light-box sign whose tube buzzes and drops out, 'flicker' 6 s loop), ka_bg_bird_flock
(18 birds crossing the sky, 'fly' 12 s loop), ka_bg_window_life (12-storey night facade where windows switch on and
off, a TV flickers, 'life' 30 s loop), ka_bg_walkers (14 pedestrians on a 30 m pavement, 'walk' 20 s loop).
All loops are seamless. run: python3 a_atmo.py [name ...]"""
from lm_common import *
from a_light import M_card, quad, glow_sprite
from a_set_orbital import gen_boxes, aabb

U = math.pi / 2

def M_haze(name='AtHaze', col=0xdfe6ee, a=.07, s=.25, tex='haze_faint.png'):
    return mat(name, col, 0, 1, emit=col, emit_s=s, tex=tex, tex_alpha=True, double=True, alpha=a)

def loop_drift(o, name, dur, amp, seed):
    r = random.Random(seed); p0 = Vector(o.location)
    d = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.2, .2))).normalized() * amp
    clip(o, name, 'location', [(0, tuple(p0)), (dur / 2, tuple(p0 + d)), (dur, tuple(p0))])

# ------------------------------------------------------------------ atmosphere
def haze_room(rt, W=20.0, D=20.0, H=5.0, n=44, seed=1, col=0xdfe6ee, a=.05):
    """soft haze filling a room: many large faint cards at random headings, plus two horizontal layers"""
    r = random.Random(seed); m = M_haze('AtHaze', col, a)
    for k in range(n):
        x, y = r.uniform(-W / 2, W / 2), r.uniform(-D / 2, D / 2)
        w = r.uniform(5, 9); h = r.uniform(2.5, H)
        q = quad(f'hz{k}', w, h, m, rt, (x, y, r.uniform(.2, 1.0)), (0, 0, r.uniform(0, math.pi)), base=True)
        loop_drift(q, 'drift', 24.0, r.uniform(.6, 1.4), seed * 100 + k)
    for k in range(2):
        q = quad(f'hz_layer{k}', W, D, M_haze('AtHazeLayer', col, a * .7), rt, (0, 0, 1.2 + k * 1.6), (U, 0, k * 1.3))
        clip(q, 'drift', 'rotation_euler', [(0, (U, 0, k * 1.3)), (12, (U, 0, k * 1.3 + .12)), (24, (U, 0, k * 1.3))])

def dust_cloud(rt, W, D, H, n, seed, z0=0.0, cx=0.0, cy=0.0, col=0xfff3dc, s=3.0, name='dust', dur=12.0):
    m = M_glow(f'AtDust{col:06x}', col, s); r = random.Random(seed)
    for g in range(3):
        grp = node(f'{name}{g}', rt, (cx, cy, z0))
        mb = MB()
        for k in range(n // 3):
            e = r.uniform(.004, .009)
            mb.box((e, e, e), (r.uniform(-W / 2, W / 2), r.uniform(-D / 2, D / 2), r.uniform(0, H)), 0, rz=r.uniform(0, 3), rx=r.uniform(0, 3))
        mb.done(f'{name}_motes{g}', [m], grp, uv=0)
        a = .25 + .1 * g
        keys = [(dur * i / 8, (cx + math.sin(i * math.pi / 4 + g) * a, cy + math.cos(i * math.pi / 4 + g * 2) * a * .7, z0 + math.sin(i * math.pi / 2 + g) * .08)) for i in range(9)]
        clip(grp, 'drift', 'location', keys)

def haze_prop(rt): haze_room(rt); rest(0)
def dust_prop(rt): dust_cloud(rt, 12, 12, 4, 3000, 9, s=1.4); rest(0)

def god_rays(rt, W=3.0, Hw=2.4, z0=.9, ang=.75, L=6.0, col=0xffe4b8, panes=(3, 2)):
    """light from a window in a wall at y=0 (room on the -y side): slanted shafts reaching the floor, a bright patch
    with the window bars' shadows, and dust caught in the beam. ang = drop angle below horizontal."""
    m = mat('AtShaft', col, 0, 1, emit=col, emit_s=2.2, tex='shaft_soft.png', tex_alpha=True, double=True, alpha=.55)
    dirv = Vector((0, -math.cos(ang), -math.sin(ang)))
    rays = node('gr_rays', rt)
    rnd = random.Random(4)
    for layer in range(3):
        for k in range(7):
            x = -W / 2 + W * (k + .5) / 7 + rnd.uniform(-.1, .1)
            zt = z0 + Hw * (.25 + .5 * layer / 2)
            top = Vector((x, -.02 - layer * .05, zt))
            # quad from the window plane along dirv; texture v=1 at the window
            length = min(L, (zt - .01) / math.sin(ang))
            w = W / 7 * 1.4
            side = Vector((1, 0, 0)) * w / 2
            bot = top + dirv * length
            vs = [tuple(bot - side), tuple(bot + side), tuple(top + side), tuple(top - side)]
            o = mesh_obj(f'gr_shaft{layer}{k}', vs, [(0, 1, 2, 3)], m, rays)
            uv = o.data.uv_layers.new(name='UVMap')
            for li, u in zip(range(4), ((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[li].uv = u
    clip(rays, 'shimmer', 'scale', cyck(6.0, [(1, 1, 1), (1.03, 1, 1), (.98, 1, 1), (1.01, 1, 1)]))
    # floor patch: the window's light on the floor with bar shadows
    pm = mat('AtPatch', col, 0, 1, emit=col, emit_s=1.4, alpha=.32, double=True)
    nx, nz = panes
    d0 = z0 / math.tan(ang); d1 = (z0 + Hw) / math.tan(ang)
    for i in range(nx):
        for j in range(nz):
            xa = -W / 2 + W * i / nx + .04; xb = -W / 2 + W * (i + 1) / nx - .04
            ya = -(d0 + (d1 - d0) * j / nz) - .04; yb = -(d0 + (d1 - d0) * (j + 1) / nz) + .04
            mesh_obj(f'gr_patch{i}{j}', [(xa, ya, .006), (xb, ya, .006), (xb, yb, .006), (xa, yb, .006)], [(0, 1, 2, 3)], pm, rt)
    # the window itself (bright pane + bars), so it can be used alone
    mesh_obj('gr_window_glow', [(-W / 2, .03, z0), (W / 2, .03, z0), (W / 2, .03, z0 + Hw), (-W / 2, .03, z0 + Hw)], [(0, 1, 2, 3)], mat('AtWindowGlow', 0xfff6e4, 0, 1, emit=0xfff6e4, emit_s=6), rt)
    bars = [aabb((.06, .06, Hw + .12), (-W / 2 + W * i / nx, 0, z0 + Hw / 2)) for i in range(nx + 1)] + \
           [aabb((W + .12, .06, .06), (0, 0, z0 + Hw * j / nz)) for j in range(nz + 1)]
    gen_boxes('gr_bars', bars, mat('AtBars', 0x2a2420, 0, .6), rt)
    # dust in the beam
    dg = node('gr_dust', rt)
    r = random.Random(11); mb = MB()
    for k in range(900):
        t = r.random(); top = Vector((r.uniform(-W / 2, W / 2), 0, z0 + r.uniform(0, Hw)))
        p = top + dirv * t * min(L, top.z / math.sin(ang)) + Vector((0, 0, r.uniform(-.1, .1)))
        e = r.uniform(.004, .008); mb.box((e, e, e), tuple(p), 0, rz=r.uniform(0, 3), rx=r.uniform(0, 3))
    mb.done('gr_motes', [M_glow('AtBeamDust', 0xfff0d0, 5)], dg, uv=0)
    clip(dg, 'drift', 'location', [(12.0 * i / 8, (math.sin(i * math.pi / 4) * .12, (math.cos(i * math.pi / 4) - 1) * .1, math.sin(i * math.pi / 2) * .05)) for i in range(9)])
def rays_prop(rt): god_rays(rt); rest(0)

def ground_mist(rt, W=40.0, n=40, seed=6, col=0xd8dee6):
    r = random.Random(seed); m = M_haze('AtMist', col, .055, .12)
    for k in range(n):
        q = quad(f'gm{k}', r.uniform(7, 12), r.uniform(.9, 1.8), m, rt, (r.uniform(-W / 2, W / 2), r.uniform(-W / 2, W / 2), 0), (0, 0, r.uniform(0, math.pi)), base=True)
        q.location.z = r.uniform(-.1, .15)
        loop_drift(q, 'drift', 30.0, r.uniform(1.0, 2.5), 500 + k)
    for k in range(3):
        q = quad(f'gm_flat{k}', r.uniform(12, 18), r.uniform(12, 18), M_haze('AtMistFlat', col, .045, .12), rt, (r.uniform(-W / 3, W / 3), r.uniform(-W / 3, W / 3), .12 + k * .06), (U, 0, r.uniform(0, 3)))
        loop_drift(q, 'drift', 30.0, 1.5, 700 + k)
def mist_prop(rt): ground_mist(rt); rest(0)

def spot_cone(rt, H=3.0, r0=.12, r1=1.0, col=0xfff0d8, a=.35, n=8):
    """visible beam under a ceiling light: fan of soft trapezoid cards around the axis (origin on the floor)"""
    m = mat(f'AtCone{col:06x}', col, 0, 1, emit=col, emit_s=a * 3, tex='shaft_soft.png', tex_alpha=True, double=True, alpha=a)
    for k in range(n):
        a_ = k * math.pi / n
        c, s = math.cos(a_), math.sin(a_)
        vs = [(-r1 * c, -r1 * s, 0), (r1 * c, r1 * s, 0), (r0 * c, r0 * s, H), (-r0 * c, -r0 * s, H)]
        o = mesh_obj(f'sc_card{k}', vs, [(0, 1, 2, 3)], m, rt)
        uv = o.data.uv_layers.new(name='UVMap')
        for li, u in zip(range(4), ((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[li].uv = u
    cyl('sc_pool', r1 * 1.1, .004, (0, 0, .002), mat(f'AtPool{col:06x}', col, 0, 1, emit=col, emit_s=.8, alpha=.25, double=True), rt, 40)
    cyl('sc_lamp', r0 * .9, .02, (0, 0, H - .02), M_glow('AtLampDisc', col, 20), rt, 24)
def cone_prop(rt): spot_cone(rt); rest(0)

# ------------------------------------------------------------------ background motion
def recolor(o, col):
    m = mat(f'AtCarPaint{col:06x}', col, .5, .25, coat=1.0)
    for c in o.children_recursive:
        if c.type != 'MESH': continue
        for i, mm in enumerate(c.data.materials):
            if mm and mm.name.startswith('CarPaint'): c.data.materials[i] = m

def wrap_keys(x0, L, T, sign):
    """linear motion along one axis over [-L/2, L/2] that loops seamlessly in T seconds, starting at x0"""
    v = L / T * sign; end = L / 2 if sign > 0 else -L / 2; start = -end
    tw = (end - x0) / v
    eps = 1 / 30
    if tw >= T - eps: return [(0, x0), (T, x0 + v * T)]
    return [(0, x0), (tw, end), (tw + eps, start), (T, x0 + v * T - (L if sign > 0 else -L))]

def traffic_lane(rt, L=80.0, T=16.0, n=10, seed=3, road=True):
    from a_outdoor import car
    r = random.Random(seed)
    if road:
        rd = box('tl_road', (L, 7.0, .06), (0, 0, -.03), mat('AtAsphalt', 0x2c2d30, 0, .75, ntex='asphalt_nrm.jpg', nstr=.7), rt); uv_box(rd, 4)
        dl = [aabb((2.0, .12, .004), (-L / 2 + 1.5 + 4 * i, 0, .002)) for i in range(int(L / 4))]
        gen_boxes('tl_dashes', dl, mat('AtLaneWhite', 0xe8e6e0, 0, .5), rt)
        for sy in (-1, 1): box(f'tl_edge{sy}', (L, .12, .004), (0, sy * 3.3, .002), mat('AtLaneWhite', 0xe8e6e0, 0, .5), rt)
    cols = [0x0c0d10, 0xe8e8ea, 0x8a8f96, 0x1a2a4a, 0x6a1418, 0x2a2c30, 0xf0f0f0, 0x3a4a3a]
    for k in range(n):
        lane = k % 2; sign = 1 if lane == 0 else -1; y = -1.75 if lane == 0 else 1.75
        x0 = -L / 2 + L * (k // 2 + r.uniform(.1, .7)) / (n // 2)
        g = node(f'tl_car{k}', rt, (x0, y, 0))
        cn = node(f'tl_body{k}', g, (0, 0, 0), (0, 0, U if sign > 0 else -U)); car(cn); recolor(cn, r.choice(cols))
        for s in (-1, 1):
            sphere(f'tl_head{k}{s}', .1, (s * .58, -1.9, .75), M_glow('AtHeadlight', 0xfff4e0, 25), cn, 10, 6, (1.4, .4, .7))
            box(f'tl_tail{k}{s}', (.32, .04, .1), (s * .6, 1.955, .8), M_glow('AtTaillight', 0xff1a1a, 10), cn)
        xs = wrap_keys(x0, L, T * r.uniform(.95, 1.0) if False else T, sign)
        clip(g, 'traffic', 'location', [(t, (x, y, 0)) for t, x in xs], linear=True)
def traffic_prop(rt): traffic_lane(rt); rest(0)

def curtain_breeze(rt, W=2.4, H=2.6, n=20, T=4.0, col=0xf4f1ea):
    """sheer curtain made of hinged strips; a travelling wave makes it billow (hung from a rod at z=H)"""
    m = mat('AtSheer', col, 0, .8, alpha=.5, double=True, ntex='fabric_gray_nrm.jpg', nstr=.4)
    cyl('cb_rod', .015, W + .3, (-W / 2 - .15, 0, H + .05), mat('AtRod', 0xb8a070, 1, .3), rt, 10, rot=(0, U, 0))
    w = W / n
    for k in range(n):
        s = node(f'cb_strip{k}', rt, (-W / 2 + (k + .5) * w, (k % 2) * .03, H))
        mb = MB()
        for j in range(12):
            mb.quad([(-w / 2 - .005, 0, -H * j / 12), (w / 2 + .005, 0, -H * j / 12), (w / 2 + .005, 0, -H * (j + 1) / 12), (-w / 2 - .005, 0, -H * (j + 1) / 12)])
        o = mb.done(f'cb_cloth{k}', [m], s, uv=0)
        amp = .22 + .08 * math.sin(k * .7)
        keys = []
        for i in range(9):
            t = T * i / 8; ph = 2 * math.pi * i / 8 - k * .45
            keys.append((t, (-abs(math.sin(ph)) * amp - .03, math.sin(ph * .5) * .04, 0)))
        keys[-1] = (T, keys[0][1])
        clip(s, 'breeze', 'rotation_euler', keys)
def curtain_prop(rt): curtain_breeze(rt); rest(0)

def cup_steam(rt, T=3.0):
    cer = mat('AtMug', 0xf2efe8, 0, .25, coat=.6)
    lathe('cs_mug', [(0, 0), (.04, 0), (.042, .005), (.045, .1), (.041, .1), (.038, .012), (0, .012)], (0, 0, 0), cer, rt, 32)
    torus('cs_handle', .028, .007, (.052, 0, .05), cer, rt, 20, 8, rot=(U, 0, 0))
    cyl('cs_coffee', .039, .002, (0, 0, .085), mat('AtCoffee', 0x2a1608, 0, .1, coat=1), rt, 28)
    cyl('cs_saucer', .075, .01, (0, 0, -.01), cer, rt, 32)
    m = mat('AtSteam', 0xffffff, 0, 1, emit=0xffffff, emit_s=.4, tex='wisp.png', tex_alpha=True, double=True, alpha=.55)
    for k in range(5):
        s = node(f'cs_wisp{k}', rt, (0, 0, .09))
        q = quad(f'cs_card{k}', .09, .22, m, s, (0, 0, 0), (0, 0, k * .63), base=True)
        ph = k / 5 * T
        keys_l, keys_s, keys_r = [], [], []
        for i in range(13):
            t = T * i / 12; u = ((t + ph) % T) / T
            keys_l.append((t, (math.sin(u * 4 + k) * .01, 0, .09 + u * .1)))
            sc = math.sin(u * math.pi) ** .8
            keys_s.append((t, (sc * (.6 + .6 * u), 1, sc * (.7 + .5 * u))))
            keys_r.append((t, (0, 0, k * .63 + u * .8)))
        clip(s, 'steam', 'location', keys_l); clip(s, 'steam', 'scale', keys_s); clip(s, 'steam', 'rotation_euler', keys_r)
def cup_prop(rt): cup_steam(rt); rest(0)

def failing_sign(rt, word='BAR', T=6.0):
    """wall-mounted light-box sign (faces -y); the tube buzzes, drops out and catches again"""
    box('fs_bracket', (.06, .5, .06), (0, .25, 1.0), mat('AtIron', 0x2a2a2a, .7, .4), rt)
    box('fs_case', (1.1, .2, .55), (0, -.05, .7), mat('AtSignCase', 0x1e2024, .3, .5), rt, bev=.02)
    lit = node('fs_lit', rt, (0, 0, 0))
    box('fs_face', (1.0, .01, .45), (0, -.155, .7), mat('AtSignFace', 0xfff2e0, 0, .5, emit=0xfff0d8, emit_s=5), lit)
    dim = box('fs_face_dim', (1.0, .01, .45), (0, -.152, .7), mat('AtSignDim', 0xd8cfc0, 0, .6), rt)
    text('fs_word', word, .3, (0, -.163, .58), mat('AtSignInk', 0x9a1a1a, 0, .5), rt, .004)
    keys = [(0, (1, 1, 1)), (1.2, (1, 1, 1)), (1.25, OFF), (1.32, (1, 1, 1)), (1.4, OFF), (1.6, OFF), (1.65, (1, 1, 1)),
            (3.5, (1, 1, 1)), (3.52, OFF), (3.56, (1, 1, 1)), (4.6, (1, 1, 1)), (4.62, OFF), (5.3, OFF), (5.35, (1, 1, 1)), (T, (1, 1, 1))]
    clip(lit, 'flicker', 'scale', keys)
    for k in range(2): cyl(f'fs_tube_end{k}', .02, .06, ((k - .5) * .9, -.13, .93), mat('AtIron', 0x2a2a2a, .7, .4), rt, 8)
def sign_prop(rt): failing_sign(rt); rest(0)

def bird(name, parent, loc, flap_T, dur, ph):
    g = node(name, parent, loc)
    m = mat('AtBird', 0x1c1c20, 0, .6)
    sphere(f'{name}_body', .06, (0, 0, 0), m, g, 8, 6, (1, 2.4, .8))
    for s in (-1, 1):
        w = node(f'{name}_w{s}', g, (s * .04, 0, .01))
        mesh_obj(f'{name}_wing{s}', [(0, .06, 0), (s * .26, .0, 0), (s * .2, -.08, 0), (0, -.05, 0)], [(0, 1, 2, 3)], mat('AtBirdWing', 0x1c1c20, 0, .6, double=True), w)
        n = int(round(dur / flap_T)); keys = []
        for i in range(n * 4 + 1):
            t = i * dur / (n * 4); a = math.sin(2 * math.pi * (i / 4) + ph) * .6
            keys.append((t, (0, -s * a, 0)))
        clip(w, 'fly', 'rotation_euler', keys)
    return g

def bird_flock(rt, n=18, dur=12.0, L=70.0, seed=2):
    """flock crossing +x at about 25 m altitude, looping (birds wrap round)"""
    r = random.Random(seed)
    for k in range(n):
        off = Vector((r.uniform(-6, 6), r.uniform(-4, 4), r.uniform(-2, 2)))
        x0 = -L / 2 + (k / n) * 10 + off.x
        g = node(f'bf_pos{k}', rt, (x0, off.y, 25 + off.z))
        b = bird(f'bf_bird{k}', g, (0, 0, 0), .36 + r.uniform(-.04, .04), dur, r.uniform(0, 6)); b.rotation_euler = (0, 0, -U)
        xs = wrap_keys(x0, L, dur, 1)
        loc = []
        for t, x in xs: loc.append((t, (x, off.y, 25 + off.z + math.sin(t * .8 + k) * .4)))
        clip(g, 'fly', 'location', loc, linear=True)
def flock_prop(rt): bird_flock(rt); rest(0)

def window_life(rt, W=20.0, floors=12, cols=10, fh=3.2, T=30.0, seed=5):
    """night facade (faces -y): concrete grid with dark glass; random windows switch on/off; one TV flickers blue"""
    r = random.Random(seed); H = floors * fh
    box('wl_mass', (W, 10, H), (0, 5, H / 2), mat('AtFacade', 0x3a3a3e, 0, .8, ntex='concrete_nrm.jpg', nstr=.6), rt)
    glass = mat('AtDarkGlass', 0x0e1318, .3, .15, coat=.6)
    warm = mat('AtWinWarm', 0xffd9a0, 0, .6, emit=0xffcf8a, emit_s=4); cool = mat('AtWinCool', 0xe8f0ff, 0, .6, emit=0xdfe8ff, emit_s=3.5)
    cw = W / cols; ww, wh = cw * .72, fh * .58
    gl = []; static = {0: [], 1: []}
    for f in range(floors):
        for c in range(cols):
            x = -W / 2 + (c + .5) * cw; z = f * fh + fh * .55
            gl.append(aabb((ww, .04, wh), (x, -.02, z)))
            u = r.random()
            if u < .3: static[r.random() < .7 and 0 or 1].append(aabb((ww - .05, .03, wh - .05), (x, -.045, z)))
            elif u < .5:
                g = node(f'wl_tog{f}_{c}', rt)
                box(f'wl_pane{f}_{c}', (ww - .05, .03, wh - .05), (x, -.045, z), warm if r.random() < .7 else cool, g)
                t_on = r.uniform(0, T); t_off = (t_on + r.uniform(5, 18)) % T
                on0 = t_on > t_off   # lit at t=0 when the on-interval wraps
                ks = sorted([(t_on, 1), (t_off, 0)])
                keys = [(0, (1, 1, 1) if on0 else OFF)]
                for t, s in ks:
                    keys.append((max(.001, t - .02), OFF if s else (1, 1, 1))); keys.append((t, (1, 1, 1) if s else OFF))
                keys.append((T, (1, 1, 1) if on0 else OFF))
                clip(g, 'life', 'scale', keys)
    gen_boxes('wl_glass', gl, glass, rt)
    if static[0]: gen_boxes('wl_lit_warm', static[0], warm, rt)
    if static[1]: gen_boxes('wl_lit_cool', static[1], cool, rt)
    mul = [aabb((.08, .1, H), (-W / 2 + c * cw, -.05, H / 2)) for c in range(cols + 1)] + [aabb((W, .12, .25), (0, -.06, f * fh)) for f in range(floors + 1)]
    gen_boxes('wl_grid', mul, mat('AtFacadeGrid', 0x4a4a50, .2, .6), rt)
    tv = node('wl_tv', rt)
    box('wl_tv_glow', (ww - .05, .03, wh - .05), (-W / 2 + 3.5 * cw, -.046, 4 * fh + fh * .55), mat('AtTvGlow', 0x7aa0ff, 0, .6, emit=0x6a90ff, emit_s=3), tv)
    clip(tv, 'life', 'scale', [(i * .5, (.6, .6, .6) if i % 3 == 1 else (1, 1, 1)) for i in range(int(T / .5))] + [(T, (1, 1, 1))])
def window_prop(rt): window_life(rt); rest(0)

def walker(name, parent, rnd):
    g = node(name, parent)
    coat = mat(f'AtCoat{(c := rnd.choice((0x22262e, 0x5a4a3a, 0x8a8f96, 0x2a3a5a, 0x6a2a2a, 0xd8d0c0))):06x}', c, 0, .75)
    pants = mat('AtPants', 0x1c1e24, 0, .8); skin = mat('AtSkin', 0xe0b494, 0, .55); hair = mat('AtHairW', 0x1a1612, 0, .6)
    hips = node(f'{name}_hips', g, (0, 0, .9))
    legs = []
    for s in (-1, 1):
        lg = node(f'{name}_leg{s}', hips, (s * .1, 0, 0))
        box(f'{name}_legm{s}', (.13, .14, .86), (0, 0, -.43), pants, lg)
        box(f'{name}_shoe{s}', (.12, .24, .07), (0, -.05, -.86), mat('AtShoe', 0x101010, 0, .4), lg)
        legs.append((lg, s))
    box(f'{name}_torso', (.42, .24, .62), (0, 0, .33), coat, hips, bev=.04)
    arms = []
    for s in (-1, 1):
        ar = node(f'{name}_arm{s}', hips, (s * .26, 0, .6))
        box(f'{name}_armm{s}', (.1, .1, .58), (0, 0, -.29), coat, ar)
        arms.append((ar, s))
    box(f'{name}_head', (.2, .22, .24), (0, 0, .8), skin, hips, bev=.05)
    box(f'{name}_hair', (.22, .24, .09), (0, .02, .91), hair, hips, bev=.03)
    if rnd.random() < .3: box(f'{name}_bag', (.08, .3, .36), (.3, 0, .15), mat('AtBag', 0x3a2418, 0, .5), hips)
    return g, hips, legs, arms

def walkers(rt, L=30.0, T=20.0, n=14, seed=8, pave=True):
    """pedestrians walking both ways along a pavement (x axis), seamless loop"""
    r = random.Random(seed)
    if pave:
        p = box('wk_pavement', (L, 4.0, .15), (0, 0, .075), mat('AtPaving', 0x9a948a, 0, .85, ntex='paving_nrm.jpg', nstr=.7), rt); uv_box(p, 1.5)
        box('wk_curb', (L, .2, .18), (0, -2.1, .09), mat('AtCurb', 0xb8b2a6, 0, .8), rt)
    stride = .72; step_T = .55
    for k in range(n):
        sign = 1 if k % 2 == 0 else -1; y = r.uniform(-1.4, -.2) if sign > 0 else r.uniform(.2, 1.4)
        speed = r.uniform(1.2, 1.5); dist = speed * T
        Lk = L  # all wrap over the pavement length; speed sets how often they pass
        x0 = -L / 2 + L * ((k * 5 % n) + r.uniform(.1, .9)) / n   # spread out along the pavement
        pos = node(f'wk_pos{k}', rt, (x0, y, .15))
        g, hips, legs, arms = walker(f'wk_p{k}', pos, r)
        g.rotation_euler = (0, 0, U if sign > 0 else -U)
        v = Lk / T * max(1, round(speed * T / Lk)); nloops = max(1, round(speed * T / Lk))
        # move nloops pavement lengths per T
        keys = []; x = x0; t = 0.0; end = L / 2 if sign > 0 else -L / 2
        segs = []
        vs = v * sign
        while t < T - 1e-6:
            tw = (end - x) / vs
            if t + tw >= T - 1e-6:
                segs.append((T, x + vs * (T - t))); break
            t += tw; segs.append((t, end)); x = -end; segs.append((t + 1 / 30, -end)); t += 1 / 30
        keys = [(0, (x0, y, .15))] + [(tt, (xx, y, .15)) for tt, xx in segs]
        clip(pos, 'walk', 'location', keys, linear=True)
        n_steps = max(2, int(round(T / step_T)) // 2 * 2); st = T / n_steps
        for lg, s in legs:
            clip(lg, 'walk', 'rotation_euler', [(i * st, (s * (.42 if i % 2 else -.42), 0, 0)) for i in range(n_steps + 1)])
        for ar, s in arms:
            clip(ar, 'walk', 'rotation_euler', [(i * st, (-s * (.35 if i % 2 else -.35), 0, 0)) for i in range(n_steps + 1)])
        clip(hips, 'walk', 'location', [(i * st / 2, (0, 0, .9 + (.03 if i % 2 else 0))) for i in range(2 * n_steps + 1)])
def walkers_prop(rt): walkers(rt); rest(0)

ASSETS = {'ka_atmo_haze_room': haze_prop, 'ka_atmo_god_rays': rays_prop, 'ka_atmo_dust_room': dust_prop, 'ka_atmo_ground_mist': mist_prop,
          'ka_atmo_spot_cone': cone_prop, 'ka_bg_traffic_lane': traffic_prop, 'ka_bg_curtain_breeze': curtain_prop, 'ka_bg_cup_steam': cup_prop,
          'ka_bg_failing_sign': sign_prop, 'ka_bg_bird_flock': flock_prop, 'ka_bg_window_life': window_prop, 'ka_bg_walkers': walkers_prop}
for _f in ASSETS.values(): _f.keep_origin = True
if __name__ == '__main__': run(ASSETS)
