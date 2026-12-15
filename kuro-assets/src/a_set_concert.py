"""Set B2: arena concert 'KURO LIVE' (original design), walk-in: a 92 x 104 m indoor arena with a 40 m stage, a giant
LED wall that switches between two graphics, LED pillars, a lighting rig of box trusses with 34 moving-head lights and
visible beams, two laser fans, eight flame jets, CO2 jets, hanging line-array speakers, a drum riser with a kit,
keyboards, amps, mic stands and wedges, a catwalk to a round B-stage, crowd barriers, a front-of-house desk, a ~3,600
person standing crowd (raised hands, light sticks) and three tiers of seated stands.
Clips: 'illuminate', 'show' (16 s loop: moving heads sweep, beams change, lasers fan, LED wall switches at 8 s, flames
fire at 4 and 12 s, CO2 at 8 s, crowd bounces), 'confetti' (10 s from 3 s: four colour clouds fall over the floor),
'flythrough' (36 s: high over the back of the arena -> down over the crowd -> along the catwalk from the B-stage ->
stage front -> turn to the crowd -> rise over the stage).
Props also exported alone: ka_concert_stage ('show'), ka_moving_head ('show'), ka_truss_section, ka_line_array,
ka_flame_jet ('show'), ka_laser_fan ('show'), ka_concert_crowd ('show'), ka_confetti_burst ('confetti'), ka_foh_desk.
Run `python3 src/textures8.py` once first (LED wall textures).
run: python3 a_set_concert.py [name ...]"""
from lm_common import *
from a_music import drum_kit, speaker_stack

U = math.pi / 2
GO = 3.0
T_SHOW = 16.0
BLACK = lambda: mat('CnBlack', 0x0d0e10, .1, .45)
DECK = lambda: mat('CnDeck', 0x111214, .2, .18, coat=.6)
TRUSS = lambda: mat('CnTruss', 0xc4c9cf, .95, .3)
STEEL = lambda: mat('ApSteel', 0xa9b0b8, .9, .3)
WALL = lambda: mat('CnWall', 0x17181c, 0, .85)
SEAT = lambda: mat('CnStandTread', 0x26282e, 0, .8)
CROWDROW = lambda: mat('CnCrowdRow', 0xffffff, 0, .8, tex='crowd_col.jpg', emit=0xffffff, emit_s=.18, emit_tex=True, double=True)
LED_A = lambda: mat('CnLedA', 0x000000, 0, .35, emit=0xffffff, emit_s=2.2, tex='led_kuro_a.jpg', emit_tex=True)
LED_B = lambda: mat('CnLedB', 0x000000, 0, .35, emit=0xffffff, emit_s=2.2, tex='led_kuro_b.jpg', emit_tex=True)
LED_P = lambda: mat('CnLedPillar', 0x000000, 0, .35, emit=0xffffff, emit_s=2.0, tex='led_pillar.jpg', emit_tex=True)
BEAMS = [(0xff3cc8, 'Mag'), (0x3cd8ff, 'Cyan'), (0xfff2dc, 'White'), (0x8a5cff, 'Violet')]
def beam_mat(col, nm): return mat(f'CnBeam{nm}', col, 0, .5, emit=col, emit_s=1.1, alpha=.05, double=True)
def lens_mat(col, nm): return M_glow(f'CnLens{nm}', col, 14)

def boxes_mesh(name, items, m, parent):
    verts, faces = [], []
    for (sx, sy, sz), (cx, cy, cz) in items:
        b = len(verts)
        for dx in (-1, 1):
            for dy in (-1, 1):
                for dz in (-1, 1): verts.append((cx + dx * sx / 2, cy + dy * sy / 2, cz + dz * sz / 2))
        faces += [(b, b + 1, b + 3, b + 2), (b + 4, b + 6, b + 7, b + 5), (b, b + 4, b + 5, b + 1),
                  (b + 2, b + 3, b + 7, b + 6), (b, b + 2, b + 6, b + 4), (b + 1, b + 5, b + 7, b + 3)]
    return mesh_obj(name, verts, faces, m, parent)

def panel(name, W, H, m, parent, loc=(0, 0, 0), rz=0.0, urep=1.0):
    """textured quad W x H facing -y (before rz), bottom centre at loc"""
    o = mesh_obj(name, [(-W / 2, 0, 0), (W / 2, 0, 0), (W / 2, 0, H), (-W / 2, 0, H)], [(0, 1, 2, 3)], m, parent)
    uv = o.data.uv_layers.new(name='UVMap')
    for li, (u, v) in zip(range(4), ((0, 0), (urep, 0), (urep, 1), (0, 1))): uv.data[li].uv = (u, v)
    o.location = loc; o.rotation_euler = (0, 0, rz); return o

def truss(name, a, b, parent, w=.45, step=.9):
    """box truss between a and b (horizontal or vertical); returns the joined object"""
    a, b = Vector(a), Vector(b); d = b - a; L = d.length; t = d.normalized()
    up = Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))
    s = t.cross(up).normalized(); u = s.cross(t).normalized()
    cs = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    obs = []
    for i, (p, q) in enumerate(cs):
        off = s * p * w / 2 + u * q * w / 2
        obs.append(stick(f'{name}_ch{i}', tuple(a + off), tuple(b + off), .025, TRUSS(), parent, 6))
    n = max(1, int(L / step))
    for k in range(n):
        p0 = a + t * (k * L / n); p1 = a + t * ((k + 1) * L / n)
        for i in range(4):
            c0, c1 = cs[i], cs[(i + 1) % 4]
            o0 = s * c0[0] * w / 2 + u * c0[1] * w / 2; o1 = s * c1[0] * w / 2 + u * c1[1] * w / 2
            obs.append(stick(f'{name}_d{k}{i}', tuple(p0 + o0), tuple(p1 + o1), .012, TRUSS(), parent, 4))
    bpy.context.view_layer.update()
    return join(name, obs, parent)

def moving_head(rt, name='mh', col=0xff3cc8, nm='Mag', phase=0.0, beam_len=22.0, show=True):
    """hangs below its origin; beam points down (-z) at rest"""
    box(f'{name}_clamp', (.2, .2, .15), (0, 0, -.08), BLACK(), rt)
    yk = node(f'{name}_pan', rt, (0, 0, -.2))
    box(f'{name}_base', (.45, .45, .18), (0, 0, -.09), BLACK(), yk, bev=.03)
    for s in (-1, 1): box(f'{name}_arm{s}', (.06, .2, .5), (s * .27, 0, -.4), BLACK(), yk)
    hd = node(f'{name}_tilt', yk, (0, 0, -.55))
    cyl(f'{name}_head', .2, .5, (0, 0, -.45), BLACK(), hd, 16)
    cyl(f'{name}_lens', .16, .02, (0, 0, -.47), lens_mat(col, nm), hd, 16)
    bm = node(f'{name}_beamn', hd, (0, 0, -.47))
    lathe(f'{name}_beam', [(.14, 0), (1.5, -beam_len)][::-1], (0, 0, 0), beam_mat(col, nm), bm, 16, close_top=False, close_bot=False)
    glow_on(bm, .4 + .3 * (phase % 1))
    if show:
        P = [math.sin(phase + k * .8) * .7 for k in range(9)]
        T = [.35 + math.cos(phase * 1.3 + k * .9) * .45 for k in range(9)]
        clip(yk, 'show', 'rotation_euler', [(k * 2.0, (0, 0, P[k % 8])) for k in range(9)])
        clip(hd, 'show', 'rotation_euler', [(k * 2.0, (T[k % 8], 0, 0)) for k in range(9)])
    return yk, hd

def moving_head_prop(rt):
    n = node('mhp', rt, (0, 0, 3.0)); moving_head(n, beam_len=6.0)
    box('mhp_bar', (1.0, .3, .3), (0, 0, 3.15), TRUSS(), rt)
    finish(1.0)

def line_array(rt, n=12):
    z = 0.0; a = 0.0
    for k in range(n):
        a += .035 if k > 3 else .0
        b = box(f'la_cab{k}', (1.3, .7, .38), (0, 0, z - .19), BLACK(), rt, bev=.02)
        b.rotation_euler = (a, 0, 0)
        box(f'la_grill{k}', (1.2, .02, .3), (0, -.36 * math.cos(a), z - .19 - .36 * math.sin(a) * 0), mat('CnGrill', 0x2a2b30, .4, .6), rt).rotation_euler = (a, 0, 0)
        z -= .39
    box('la_frame', (1.5, .8, .12), (0, 0, .1), BLACK(), rt)
    for s in (-1, 1): stick(f'la_chain{s}', (s * .6, 0, .16), (s * .6, 0, 3.0), .015, STEEL(), rt, 4)

def flame_jet(rt, t_bursts=(4.0, 4.7, 12.0, 12.7), show=True):
    box('fj_base', (.6, .6, .35), (0, 0, .175), BLACK(), rt, bev=.04)
    cyl('fj_nozzle', .08, .2, (0, 0, .35), STEEL(), rt, 10)
    fl = node('fj_flame', rt, (0, 0, .55)); fl.scale = OFF
    lathe('fj_fire', [(0, 0), (.25, .4), (.55, 1.5), (.45, 2.8), (.2, 3.8), (0, 4.4)], (0, 0, 0), M_glow('CnFlame', 0xff8a1a, 18), fl, 18)
    lathe('fj_core', [(0, 0), (.12, .3), (.25, 1.2), (.15, 2.4), (0, 3.0)], (0, 0, 0), M_glow('CnFlameCore', 0xfff2a0, 30), fl, 12)
    if show:
        k = [(0, OFF)]
        for t in t_bursts: k += [(t - .01, OFF), (t + .12, (1, 1, 1)), (t + .45, (1.1, 1.1, 1.05)), (t + .6, OFF)]
        k.append((T_SHOW, OFF)); clip(fl, 'show', 'scale', k)

def flame_prop(rt): flame_jet(rt, (1.0, 1.7, 4.0)); rest(0)

def co2_jet(rt, t0=8.0):
    box('co_base', (.5, .5, .3), (0, 0, .15), BLACK(), rt, bev=.03)
    fl = node('co_cloud', rt, (0, 0, .4)); fl.scale = OFF
    lathe('co_plume', [(0, 0), (.3, 1.0), (1.2, 4.0), (1.6, 6.5), (0, 7.2)], (0, 0, 0), mat('CnCO2', 0xf4f8ff, 0, .9, emit=0xffffff, emit_s=.6, alpha=.22, double=True), fl, 16)
    clip(fl, 'show', 'scale', [(0, OFF), (t0, OFF), (t0 + .3, (1, 1, 1)), (t0 + 1.6, (1.3, 1.3, 1.1)), (t0 + 2.2, OFF), (T_SHOW, OFF)])

def laser_fan(rt, col=0x3cff6a, n=7, spread=.9, L=70.0, phase=0.0, show=True):
    box('lf_body', (.5, .4, .3), (0, 0, .15), BLACK(), rt, bev=.03)
    fn = node('lf_fan', rt, (0, .21, .2))
    m = M_glow(f'CnLaser{col:06x}', col, 9)
    for k in range(n):
        a = -spread / 2 + spread * k / (n - 1)
        stick(f'lf_beam{k}', (0, 0, 0), (math.sin(a) * L, math.cos(a) * L, 0), .007, m, fn, 4)
    glow_on(fn, .6)
    if show:
        clip(fn, 'show', 'rotation_euler', [(k * 1.0, ((.05 + .22 * (.5 + .5 * math.sin(phase + k * .7))), 0, .35 * math.sin(phase + k * .5))) for k in range(17)])

def laser_prop(rt): laser_fan(rt, L=20.0); finish(1.0)

def confetti(rt, cols=(0xffd24a, 0xff5ab4, 0x4ad8ff, 0xf4f4f4), area=(60, 55), y0=15.0, z0=28.0, t0=GO, n=320):
    random.seed(9)
    for ci, c in enumerate(cols):
        g = node(f'cf_cloud{ci}', rt, (0, 0, 0)); g.scale = OFF
        verts, faces = [], []
        for k in range(n):
            x = random.uniform(-area[0] / 2, area[0] / 2); y = y0 + random.uniform(0, area[1]); z = z0 + random.uniform(-2, 3)
            a = random.uniform(0, 6.28); b_ = random.uniform(-1, 1)
            dx, dy = math.cos(a) * .06, math.sin(a) * .06; dz = .045
            i = len(verts); verts += [(x - dx, y - dy, z - dz * b_), (x + dx, y + dy, z - dz), (x + dx, y + dy, z + dz), (x - dx, y - dy, z + dz * b_)]
            faces.append((i, i + 1, i + 2, i + 3))
        mesh_obj(f'cf_bits{ci}', verts, faces, mat(f'CnConfetti{c:06x}', c, .3, .35, emit=c, emit_s=.4, double=True), g)
        ph = ci * .7
        k = [(0, OFF, (0, 0, 0)), (t0, (1, 1, 1), (0, 0, 0))]
        clip(g, 'confetti', 'scale', [(0, OFF), (t0 - .01, OFF), (t0, (1, 1, 1)), (t0 + 10, (1, 1, 1)), (t0 + 10.2, OFF)])
        clip(g, 'confetti', 'location', [(t0 + i, (math.sin(ph + i * .6) * 1.5, math.cos(ph + i * .5) * 1.2, -z0 * (i / 10) ** 1.1)) for i in range(11)])

def confetti_prop(rt): confetti(rt, area=(12, 10), y0=-5, z0=8, n=150); rest(0)

def crowd_block(rt, x0, x1, y0, y1, skip=None, seed=1, step=1.0, show=True):
    """standing crowd facing -y. groups bounce out of phase in 'show'."""
    rnd = random.Random(seed)
    SHIRTS = [0x111114, 0x1d1f26, 0xd8d8d8, 0x8e1f2c, 0x243f7a, 0x111114, 0x3a3d45, 0x2b2b2b]
    SKINS = [0xf0cba8, 0xd9a47a, 0xa86e4a, 0x6e4a32]
    G = 4
    lists = {g: {'shirt': {c: [] for c in SHIRTS}, 'leg': [], 'skin': {c: [] for c in SKINS}, 'hair': [], 'glow': []} for g in range(G)}
    y = y0
    count = 0
    while y < y1:
        x = x0 + rnd.uniform(0, step * .5)
        while x < x1:
            px, py = x + rnd.uniform(-.25, .25), y + rnd.uniform(-.25, .25)
            x += step * rnd.uniform(.8, 1.2)
            if skip and skip(px, py): continue
            if rnd.random() < .12: continue
            g = rnd.randrange(G); L = lists[g]; h = rnd.uniform(1.58, 1.9); s = h / 1.75
            sh = rnd.choice(SHIRTS); sk = rnd.choice(SKINS)
            L['leg'].append(((.34 * s, .2 * s, .85 * s), (px, py, .425 * s)))
            L['shirt'][sh].append(((.44 * s, .24 * s, .62 * s), (px, py, (.85 + .31) * s)))
            L['skin'][sk].append(((.2 * s, .22 * s, .25 * s), (px, py, 1.6 * s)))
            L['hair'].append(((.21 * s, .2 * s, .08 * s), (px, py + .02, 1.73 * s)))
            r = rnd.random()
            if r < .45:   # both arms up
                for sx in (-1, 1): L['shirt'][sh].append(((.1 * s, .1 * s, .6 * s), (px + sx * .24 * s, py, 1.72 * s)))
                if rnd.random() < .5: L['glow'].append(((.06, .06, .14), (px + .24 * s, py - .02, 2.08 * s)))
            elif r < .75:  # one arm up
                L['shirt'][sh].append(((.1 * s, .1 * s, .6 * s), (px + .24 * s, py, 1.72 * s)))
                if rnd.random() < .6: L['glow'].append(((.05, .03, .1), (px + .24 * s, py - .02, 2.08 * s)))
            count += 1
        y += step * rnd.uniform(.85, 1.15)
    for g in range(G):
        gn = node(f'crowd_g{g}', rt); L = lists[g]
        boxes_mesh(f'crowd_legs{g}', L['leg'], mat('CnJeans', 0x232a3a, 0, .85), gn)
        boxes_mesh(f'crowd_hair{g}', L['hair'], mat('CnHair', 0x1a1612, 0, .8), gn)
        for c, it in L['shirt'].items():
            if it: boxes_mesh(f'crowd_shirt{g}_{c:06x}', it, mat(f'CnShirt{c:06x}', c, 0, .75), gn)
        for c, it in L['skin'].items():
            if it: boxes_mesh(f'crowd_skin{g}_{c:06x}', it, mat(f'CnSkin{c:06x}', c, 0, .6), gn)
        if L['glow']:
            gl = node(f'crowd_glow{g}', gn); glow_on(gl, .5 + .1 * g)
            boxes_mesh(f'crowd_sticks{g}', L['glow'], M_glow('CnLightstick' if g % 2 else 'CnPhone', 0xff6ad0 if g % 2 else 0xe8f4ff, 9), gl)
        if show:
            amp = .1 + .03 * (g % 2)
            ks = [(i * .125, (0, 0, amp * (.5 + .5 * math.sin(2 * math.pi * i * .125 / .5 + g * U)))) for i in range(129)]
            clip(gn, 'show', 'location', ks)
    return count

def crowd_prop(rt): crowd_block(rt, -6, 6, -4, 4, seed=3); finish(1.0)

def foh_desk(rt):
    box('fh_riser', (6, 4, .8), (0, 0, .4), BLACK(), rt)
    box('fh_desk', (3.2, 1.2, .9), (0, -.6, 1.25), mat('CnDesk', 0x2a2c32, .3, .4), rt, bev=.04)
    gl = node('fh_glow', rt)
    o = box('fh_surface', (3.0, 1.0, .03), (0, -.6, 1.72), mat('CnFaders', 0x15161a, .2, .3), rt); o.rotation_euler = (-.25, 0, 0)
    for k in range(24): box(f'fh_fader{k}', (.04, .2, .03), (-1.4 + k * .12, -.65, 1.75), M_glow('CnFaderLed', 0x5cff8a if k % 4 else 0xff4a4a, 3), gl)
    for s in (-1, 1): box(f'fh_screen{s}', (1.0, .05, .65), (s * .8, -.05, 2.1), M_glow('CnFOHScreen', 0x4ab4ff, 2), gl)
    for s in (-1, 1):
        for x in (-3, 3): stick(f'fh_post{s}{x}', (x, s * 2, .8), (x, s * 2, 3.6), .05, STEEL(), rt, 6)
    box('fh_roof', (6.4, 4.4, .1), (0, 0, 3.65), BLACK(), rt)
    glow_on(gl, .5)

def foh_prop(rt): foh_desk(rt); finish(1.0)

def wedge(rt):
    o = box('wd_box', (.7, .5, .32), (0, 0, .16), BLACK(), rt, bev=.02); o.rotation_euler = (.35, 0, 0)

def mic_stand(rt):
    cyl('ms_base', .15, .02, (0, 0, 0), BLACK(), rt, 16)
    stick('ms_pole', (0, 0, 0), (0, 0, 1.45), .012, BLACK(), rt, 6)
    stick('ms_boom', (0, 0, 1.45), (0, .25, 1.55), .01, BLACK(), rt, 6)
    sphere('ms_mic', .035, (0, .3, 1.57), mat('CnMicGrill', 0x8a8f96, .9, .4), rt, 10, 6, (1, 1.6, 1))

def keyboard_rig(rt):
    for s in (-1, 1): stick(f'kb_leg{s}', (s * .5, -.2, 0), (-s * .5, .2, .85), .02, BLACK(), rt, 6)
    box('kb_board', (1.3, .35, .1), (0, 0, .92), BLACK(), rt, bev=.01)
    box('kb_keys', (1.2, .15, .02), (0, -.1, .98), mat('CnKeys', 0xf2f2f0, 0, .4), rt)
    box('kb_board2', (1.3, .35, .1), (0, .15, 1.2), mat('CnSynthRed', 0xc8283a, .2, .35), rt, bev=.01)

# ------------------------------------------------------------------ stage block (used alone and in the arena)
SW, SD, SH = 40.0, 14.0, 2.0     # stage width, depth (y 0..SD), deck height
def stage(rt):
    box('cs_deck', (SW, SD, SH), (0, SD / 2, SH / 2), DECK(), rt)
    box('cs_skirt', (SW + .1, .05, SH - .1), (0, SD + .02, SH / 2), mat('CnSkirt', 0x0a0a0c, 0, .95), rt)
    for s in (-1, 1): box(f'cs_wing{s}', (8, SD, SH), (s * (SW / 2 + 4), SD / 2, SH / 2), BLACK(), rt)
    gl = node('cs_glow', rt)
    box('cs_edge', (SW, .06, .06), (0, SD - .03, SH + .03), M_glow('CnEdgeLed', 0x3cd8ff, 6), gl)
    # LED wall (two graphics, switched in 'show') + frame + pillars
    lw = node('cs_ledwall', rt, (0, 1.3, SH), (0, 0, math.pi))
    a = node('cs_led_a', lw); b = node('cs_led_b', lw); b.scale = OFF
    panel('cs_led_a_panel', 36, 12, LED_A(), a, (0, 0, 0))
    panel('cs_led_b_panel', 36, 12, LED_B(), b, (0, -.01, 0))
    clip(a, 'show', 'scale', [(0, (1, 1, 1)), (8.0, (1, 1, 1)), (8.05, OFF), (T_SHOW - .05, OFF), (T_SHOW, (1, 1, 1))])
    clip(b, 'show', 'scale', [(0, OFF), (8.0, OFF), (8.05, (1, 1, 1)), (T_SHOW - .05, (1, 1, 1)), (T_SHOW, OFF)])
    glow_on(lw, .2)
    box('cs_ledframe', (36.8, .6, 12.8), (0, 1.0, SH + 6), BLACK(), rt)
    for s in (-1, 1):
        p = node(f'cs_pillar{s}', rt, (s * 22.5, 2.5, SH), (0, 0, math.pi)); panel(f'cs_pillar_panel{s}', 3.6, 14, LED_P(), p); glow_on(p, .25)
        box(f'cs_pillar_back{s}', (3.8, .5, 14.2), (s * 22.5, 2.2, SH + 7), BLACK(), rt)
    # risers, band gear
    box('cs_drumriser', (5, 4, .6), (0, 5.5, SH + .3), BLACK(), rt, bev=.03)
    box('cs_drumriser_led', (5.02, .04, .1), (0, 7.5, SH + .3), M_glow('CnEdgeLed', 0x3cd8ff, 6), gl)
    place(drum_kit, rt, 'cs_drums', (0, 5.2, SH + .6), rz=math.pi, sc=1.1)
    box('cs_keyriser', (4, 3, .4), (-9, 6, SH + .2), BLACK(), rt, bev=.03)
    place(keyboard_rig, rt, 'cs_keys', (-9, 6.2, SH + .4), rz=math.pi)
    for s in (-1, 1): place(speaker_stack, rt, f'cs_amp{s}', (s * 12, 4.5, SH), rz=math.pi, sc=1.3)
    for k, x in enumerate((-8, 0, 8)): place(mic_stand, rt, f'cs_mic{k}', (x, SD - 1.5, SH), rz=math.pi)
    for k in range(8): place(wedge, rt, f'cs_wedge{k}', (-14 + k * 4, SD - .6, SH), rz=math.pi)
    for k in range(8): place(flame_jet, rt, f'cs_flame{k}', (-17.5 + k * 5, SD - .4, SH))
    for k, x in enumerate((-19, -15, 15, 19)): place(co2_jet, rt, f'cs_co2{k}', (x, SD - 2.0, SH))
    for k, (x, col) in enumerate(((-6, 0x3cff6a), (6, 0x3cd8ff))): place(laser_fan, rt, f'cs_laser{k}', (x, SD - .3, SH), col=col, phase=k * 1.7)
    glow_on(gl, .2)
    # rig: trusses, ground-support towers, moving heads, line arrays
    TZ = 17.0
    for k, (y, z) in enumerate(((2.8, TZ + .5), (8.0, TZ + 1.0), (13.0, TZ))):
        truss(f'cs_truss{k}', (-23, y, z), (23, y, z), rt)
        nmh = (8, 8, 10)[k]
        for i in range(nmh):
            x = -20 + 40 * i / (nmh - 1); col, nm = BEAMS[(i + k) % 4]
            mh = node(f'cs_mh{k}_{i}', rt, (x, y, z - .25)); moving_head(mh, f'mh{k}_{i}', col, nm, phase=i * .6 + k)
    for s in (-1, 1):
        for y in (2.8, 13.0): truss(f'cs_tower{s}{y}', (s * 23, y, 0), (s * 23, y, TZ + .5), rt)
        truss(f'cs_sidetruss{s}', (s * 23, 2.8, TZ + .5), (s * 23, 13.0, TZ), rt)
        la = node(f'cs_linearray{s}', rt, (s * 25.5, SD + 1.0, 16.0), (0, 0, math.pi - s * .25)); line_array(la)
    return gl

def stage_prop(rt): stage(rt); finish(2.0)
stage_prop.keep_origin = True

def truss_prop(rt): truss('ts_truss', (-3, 0, 0), (3, 0, 0), rt)
def line_array_prop(rt): n = node('lap', rt, (0, 0, 5.0)); line_array(n)

# ------------------------------------------------------------------ the arena
AX, AY0, AY1, AH = 54.0, -8.0, 96.0, 32.0
CW_Y1, BS_Y, BS_R = 41.0, 44.0, 5.0      # catwalk end, B-stage centre and radius

def arena(rt):
    random.seed(5)
    box('ar_floor', (2 * AX, AY1 - AY0, .1), (0, (AY0 + AY1) / 2, -.05), mat('CnFloor', 0x2a2b2e, .1, .55), rt)
    for s in (-1, 1): box(f'ar_wall{s}', (1, AY1 - AY0, AH), (s * (AX + .5), (AY0 + AY1) / 2, AH / 2), WALL(), rt)
    box('ar_wall_back', (2 * AX + 2, 1, AH), (0, AY1 + .5, AH / 2), WALL(), rt)
    box('ar_wall_front', (2 * AX + 2, 1, AH), (0, AY0 - .5, AH / 2), WALL(), rt)
    box('ar_roof', (2 * AX + 2, AY1 - AY0 + 2, 1), (0, (AY0 + AY1) / 2, AH + .5), WALL(), rt)
    girders = [((.6, AY1 - AY0, 1.6), (x, (AY0 + AY1) / 2, AH - .8)) for x in range(-50, 51, 10)]
    girders += [((2 * AX, .4, .8), (0, y, AH - 2.0)) for y in range(0, 96, 8)]
    boxes_mesh('ar_girders', girders, mat('CnGirder', 0x3a3d44, .6, .5), rt)
    stage(rt)
    # catwalk, B-stage, barriers
    box('ar_catwalk', (3.2, CW_Y1 - SD, SH), (0, (SD + CW_Y1) / 2, SH / 2), DECK(), rt)
    cyl('ar_bstage', BS_R, SH, (0, BS_Y, 0), DECK(), rt, 48)
    gl = node('ar_glow', rt)
    for s in (-1, 1): box(f'ar_cw_led{s}', (.06, CW_Y1 - SD, .06), (s * 1.6, (SD + CW_Y1) / 2, SH + .03), M_glow('CnEdgeLed', 0x3cd8ff, 6), gl)
    torus('ar_bs_led', BS_R, .04, (0, BS_Y, SH + .02), M_glow('CnEdgeLed', 0x3cd8ff, 6), gl, 64, 6)
    glow_on(gl, .2)
    bar = []
    bar.append(((SW, .5, 1.2), (0, SD + 2.0, .6)))
    for s in (-1, 1):
        bar.append(((.5, CW_Y1 - SD - 2, 1.2), (s * 3.4, (SD + 2.0 + BS_Y - BS_R) / 2 + 1, .6)))
    boxes_mesh('ar_barriers', bar, mat('CnBarrier', 0x8a9098, .8, .4), rt)
    torus('ar_bs_barrier', BS_R + 2.0, .25, (0, BS_Y, 1.0), mat('CnBarrier', 0x8a9098, .8, .4), rt, 48, 6)
    # standing crowd on the floor
    def skip(x, y):
        if y < SD + 2.6: return True
        if abs(x) < 4.0 and y < BS_Y: return True
        if (x * x + (y - BS_Y) ** 2) < (BS_R + 2.6) ** 2: return True
        if abs(x) < 3.6 and 60 < y < 66: return True
        return False
    crowd_block(rt, -36, 36, SD + 2.6, 76, skip, seed=7)
    place(foh_desk, rt, 'ar_foh', (0, 63, 0))
    # seated stands: two sides + back, 18 rows each, with crowd rows and scattered lights
    tread, rise, z0 = .85, .5, 1.6
    st, crow, dots = [], [], []
    for r in range(18):
        z = z0 + r * rise
        for s in (-1, 1):
            x = s * (37.0 + r * tread)
            st.append(((tread, 66, z), (x + s * tread / 2, 47, z / 2)))
            panel(f'ar_row{s}_{r}', 66, .95, CROWDROW(), rt, (x + s * .25, 47, z), rz=-s * U, urep=11)
            for k in range(10): dots.append(((.05, .05, .1), (x + s * .3, random.uniform(15, 79), z + random.uniform(1.0, 1.4))))
        y = 80.0 + r * tread
        st.append(((74 + 2 * r * tread, tread, z), (0, y + tread / 2, z / 2)))
        panel(f'ar_rowb_{r}', 74 + 2 * r * tread, .95, CROWDROW(), rt, (0, y + .25, z), rz=0, urep=12 + r * .28)
        for k in range(8): dots.append(((.05, .05, .1), (random.uniform(-36, 36), y + .3, z + random.uniform(1.0, 1.4))))
    boxes_mesh('ar_stands', st, SEAT(), rt)
    for s in (-1, 1): box(f'ar_standfront{s}', (.3, 66, z0), (s * 36.9, 47, z0 / 2), mat('CnStandFront', 0x1b2b55, .2, .4), rt)
    box('ar_standfront_b', (74, .3, z0), (0, 79.9, z0 / 2), mat('CnStandFront', 0x1b2b55, .2, .4), rt)
    sd = node('ar_stand_lights', rt); boxes_mesh('ar_stand_dots', dots, M_glow('CnPhone', 0xe8f4ff, 9), sd); glow_on(sd, .7)
    # houselights ring + exit signs
    hl = node('ar_house', rt)
    for k in range(10):
        for s in (-1, 1): box(f'ar_exit{s}{k}', (.05, .8, .3), (s * (AX - .05), 10 + k * 8, 13), M_glow('CnExit', 0x3cff6a, 4), hl)
    glow_on(hl, .1)
    # beams over the crowd: a round truss pod above the B-stage
    pod = []
    for k in range(16):
        a0, a1 = k * math.pi / 8, (k + 1) * math.pi / 8
        pod.append(truss(f'ar_pod{k}', (7 * math.cos(a0), BS_Y + 7 * math.sin(a0), 15), (7 * math.cos(a1), BS_Y + 7 * math.sin(a1), 15), rt, step=1.4))
    bpy.context.view_layer.update(); join('ar_pod', pod, rt)
    for i in range(8):
        a = i * math.pi / 4; col, nm = BEAMS[i % 4]
        mh = node(f'ar_podmh{i}', rt, (7 * math.cos(a), BS_Y + 7 * math.sin(a), 14.75)); moving_head(mh, f'pmh{i}', col, nm, phase=i * .9 + 3, beam_len=16.0)
    for s in (-1, 1): stick(f'ar_podcable{s}', (s * 7, BS_Y, 15.2), (s * 7, BS_Y, AH - 1.6), .02, STEEL(), rt, 4)
    confetti(rt)
    # fly-through (36 s)
    flycam(rt, [(0, (0, 92, 22), (U - .28, 0, math.pi)), (6.0, (0, 72, 12.5), (U - .2, 0, math.pi)), (11.0, (0, 52, 6.5), (U - .1, 0, math.pi)),
                (15.0, (0, BS_Y, SH + 1.9), (U - .02, 0, math.pi)), (20.0, (0, 27, SH + 1.9), (U - .02, 0, math.pi)), (24.0, (0, 16, SH + 1.9), (U, 0, math.pi)),
                (27.0, (0, 12.5, SH + 1.9), (U + .02, 0, 1.5 * math.pi)), (30.0, (0, 12.0, SH + 1.9), (U + .06, 0, 2 * math.pi)),
                (36.0, (0, 6.0, 14.0), (U - .38, 0, 2 * math.pi))])
    finish(2.0)
arena.keep_origin = True

ASSETS = {'ka_set_concert': arena, 'ka_concert_stage': stage_prop, 'ka_moving_head': moving_head_prop, 'ka_truss_section': truss_prop,
          'ka_line_array': line_array_prop, 'ka_flame_jet': flame_prop, 'ka_laser_fan': laser_prop, 'ka_concert_crowd': crowd_prop,
          'ka_confetti_burst': confetti_prop, 'ka_foh_desk': foh_prop}
if __name__ == '__main__': run(ASSETS)
