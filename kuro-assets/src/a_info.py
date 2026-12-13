"""Batch 33: 3D infographic kit for explainer beats. Everything stands upright facing -Y (the camera), chunky and bevelled,
in KURO teal/magenta + warm accents. Each has a build-in clip that you can scrub.  run: python3 a_info.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector

TEAL, MAG, GOLD, CORAL, SKY, INK, PAPER = 0x15aba4, 0xdb078f, 0xffc04a, 0xff6a4a, 0x4aa8ff, 0x1b1d21, 0xf4f2ee
COLS = [TEAL, MAG, GOLD, CORAL, SKY]
def P(name, col): return mat(name, col, 0, .35, coat=.6)
def pop(ob, name, t0, dur=.25, to=(1, 1, 1)):
    clip(ob, name, 'scale', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + dur * .7, tuple(v * 1.12 for v in to)), (t0 + dur, to)])
def node(name, parent, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); link(o, parent); o.location = loc; return o

def wedge(name, r_in, r_out, a0, a1, depth, m, parent, n=24):
    """annular/pie slice in the XZ plane, extruded along -Y..+Y"""
    pts = [(math.cos(a0 + (a1 - a0) * i / n) * r_out, math.sin(a0 + (a1 - a0) * i / n) * r_out) for i in range(n + 1)]
    if r_in > 0: pts += [(math.cos(a1 - (a1 - a0) * i / n) * r_in, math.sin(a1 - (a1 - a0) * i / n) * r_in) for i in range(n + 1)]
    else: pts.append((0, 0))
    return extrude_shape(name, pts, depth, m, parent, bev=.008)

# ------------------------------------------------------------ pie chart ('build': slices pop, then one slice slides out)
def pie_chart(rt):
    rest(1.4)
    g = node('pie', rt, (0, 0, .62))
    shares = [.38, .24, .18, .12, .08]; a = math.pi / 2
    for k, sh in enumerate(shares):
        a1 = a - sh * 2 * math.pi
        sl = node(f'slice{k}', g)
        wedge(f'slice_mesh{k}', 0, .55, a1, a, .12 + .02 * (k == 0), P(f'Pie{k}', COLS[k]), sl)
        mid = (a + a1) / 2
        pop(sl, 'build', .1 + k * .12)
        if k == 0:
            clip(sl, 'build', 'location', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.3, (math.cos(mid) * .12, -.05, math.sin(mid) * .12))])
        a = a1
    lathe('pie_stand', [(0, 0), (.25, 0), (.25, .03), (.04, .05), (.04, .07), (0, .07)], (0, .0, 0), P('Stand', INK), rt, 32)

# ------------------------------------------------------------ line graph ('draw': line grows point by point)
def line_graph(rt):
    rest(2.0)
    W, H = 1.6, 1.0
    box('backplate', (W + .2, .04, H + .2), (0, .05, H / 2 + .1), P('Plate', PAPER), rt, bev=.02)
    for k in range(5): box(f'grid{k}', (W, .005, .006), (0, .025, .2 + k * H / 5), mat('Grid', 0xd0d0cc, 0, .6), rt)
    box('axis_x', (W + .05, .03, .025), (0, .01, .15), P('Axis', INK), rt)
    box('axis_y', (.025, .03, H + .05), (-W / 2, .01, H / 2 + .15), P('Axis', INK), rt)
    ys = [.15, .32, .26, .52, .48, .78, .92]
    pts = [Vector((-W / 2 + .1 + i * (W - .2) / (len(ys) - 1), -.02, .15 + y * H * .9)) for i, y in enumerate(ys)]
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]; seg = node(f'seg{i}', rt, tuple(a))
        d = b - a; L = d.length
        c = cyl(f'seg_c{i}', .018, L, (0, 0, 0), P('Line', MAG), seg, 12, rot=(0, math.atan2(d.x, d.z), 0))
        t0 = .2 + i * .25
        clip(seg, 'draw', 'scale', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + .01, (1, 1, .001)), (t0 + .25, (1, 1, 1))])
        seg.scale = (1, 1, 1)
    for i, p in enumerate(pts):
        dot = sphere(f'dot{i}', .04, tuple(p), P('Dot', TEAL), rt, 16, 10)
        pop(dot, 'draw', .2 + i * .25 - .05, .15)
    ar = cyl('trend_tip', .05, .1, tuple(pts[-1] + Vector((.04, 0, .06))), P('Line', MAG), rt, 16, r2=.0, rot=(0, .6, 0))
    pop(ar, 'draw', .2 + (len(pts) - 1) * .25)

# ------------------------------------------------------------ venn ('merge': circles slide together, overlap glows)
def venn(rt):
    rest(1.4)
    for k, (x, col) in enumerate(((-.32, TEAL), (.32, MAG))):
        c = node(f'circle{k}', rt, (x * 2, 0, .6))
        cyl(f'disc{k}', .45, .03, (0, 0, 0), mat(f'Venn{k}', col, 0, .3, alpha=.55, coat=.4), c, 64, rot=(math.pi / 2, 0, 0))
        torus(f'rim{k}', .45, .015, (0, 0, 0), P(f'VennRim{k}', col), c, 64, 8, rot=(math.pi / 2, 0, 0))
        clip(c, 'merge', 'location', [(0, (x * 2, 0, .6)), (1.0, (x, 0, .6))])
    a = math.atan2(math.sqrt(.45 ** 2 - .32 ** 2), .32)
    lens = [(-.32 + .45 * math.cos(-a + 2 * a * i / 16), .45 * math.sin(-a + 2 * a * i / 16)) for i in range(17)]
    lens += [(.32 - .45 * math.cos(a - 2 * a * i / 16), .45 * math.sin(a - 2 * a * i / 16)) for i in range(1, 16)]
    mid = node('overlap', rt, (0, -.03, .6))
    extrude_shape('overlap_glow', lens, .04, mat('VennMid', 0xffffff, 0, .3, emit=0xfff0fa, emit_s=2.5), mid, bev=.006)
    pop(mid, 'merge', 1.0, .3)
    box('base', (1.6, .3, .06), (0, 0, .03), P('Stand', INK), rt, bev=.02)

# ------------------------------------------------------------ timeline ('advance': markers pop left to right)
def timeline(rt):
    rest(2.0)
    L = 3.0
    box('bar', (L, .08, .06), (0, 0, .6), P('Bar', INK), rt, bev=.02)
    prog = node('progress', rt, (-L / 2, -.01, .6))
    box('progress_fill', (L, .085, .065), (L / 2, 0, 0), P('Fill', TEAL), prog, bev=.02)
    clip(prog, 'advance', 'scale', [(0, (0, 1, 1)), (2.0, (1, 1, 1))])
    prog.scale = (1, 1, 1)
    for k in range(5):
        x = -L / 2 + .2 + k * (L - .4) / 4
        mk = node(f'marker{k}', rt, (x, 0, .6))
        cyl(f'marker_disc{k}', .09, .1, (0, -.05, 0), P(f'Marker{k}', COLS[k]), mk, 32, rot=(math.pi / 2, 0, 0))
        cyl(f'marker_stem{k}', .01, .25 if k % 2 == 0 else .2, (0, 0, .09) if k % 2 == 0 else (0, 0, -.29), P('Bar', INK), mk, 8)
        pz = .42 if k % 2 == 0 else -.42
        box(f'plate{k}', (.38, .03, .16), (0, 0, pz), P('Plate', PAPER), mk, bev=.02)
        text(f'year{k}', ('-399', '1641', '1781', '1883', '1949')[k], .095, (0, -.018, pz - .025), P('Ink', INK), mk, .006)
        pop(mk, 'advance', .1 + k * .4)
    for s in (-1, 1): box(f'leg{s}', (.05, .05, .6), (s * (L / 2 - .1), .05, .3), P('Bar', INK), rt)

# ------------------------------------------------------------ cycle arrows ('spin')
def cycle_arrows(rt):
    g = node('cycle', rt, (0, 0, .7))
    for k in range(3):
        a0 = k * 2 * math.pi / 3 + .25; a1 = a0 + 2 * math.pi / 3 - .5
        wedge(f'arc{k}', .38, .5, a0, a1, .08, P(f'Cyc{k}', COLS[k]), g)
        tip = extrude_shape(f'head{k}', [(0, -.12), (.16, 0), (0, .12)], .08, P(f'Cyc{k}', COLS[k]), g, bev=.006)
        tip.location = (math.cos(a1) * .44, 0, math.sin(a1) * .44); tip.rotation_euler = (0, -(a1 + math.pi / 2), 0)
    clip(g, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (4, (0, -2 * math.pi, 0))], linear=True)
    sphere('hub', .12, (0, -.02, .7), P('Hub', PAPER), rt, 24, 12, (1, .5, 1))

# ------------------------------------------------------------ seesaw / trade-off ('tilt')
def seesaw(rt):
    rest(1.1)
    extrude_shape('fulcrum', [(-.25, 0), (.25, 0), (0, .45)], .3, P('Fulcrum', INK), rt, bev=.01)
    bm = node('beam', rt, (0, 0, .48))
    box('plank', (2.2, .3, .06), (0, 0, 0), P('Plank', TEAL), bm, bev=.015)
    box('heavy', (.35, .3, .35), (-.85, 0, .21), P('Heavy', MAG), bm, bev=.03)
    text('heavy_txt', 'A', .18, (-.85, -.152, .16), P('Ink', PAPER), bm, .01)
    sphere('light', .14, (.85, 0, .17), P('Light', GOLD), bm, 24, 12)
    clip(bm, 'tilt', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, -.22, 0)), (.9, (0, -.16, 0)), (1.1, (0, -.2, 0))])

# ------------------------------------------------------------ pyramid of needs ('stack': tiers drop in)
def pyramid(rt):
    rest(1.6)
    n = 5; H = .25
    for k in range(n):
        w0 = 1.6 * (1 - k / n); w1 = 1.6 * (1 - (k + 1) / n)
        t = node(f'tier{k}', rt, (0, 0, k * H))
        extrude_shape(f'tier_mesh{k}', [(-w0 / 2 + .01, .005), (w0 / 2 - .01, .005), (w1 / 2 + .01, H - .005), (-w1 / 2 - .01, H - .005)], .35, P(f'Tier{k}', COLS[k]), t, bev=.01)
        clip(t, 'stack', 'location', [(0, (0, 0, k * H + 2)), (.2 + k * .25, (0, 0, k * H + 2)), (.4 + k * .25, (0, 0, k * H - .03)), (.5 + k * .25, (0, 0, k * H))])

# ------------------------------------------------------------ 0-9 digits & symbols (separate named nodes, each pops)
def digits(rt):
    rest(1.1)
    chars = '0123456789%+-=?'
    for i, ch in enumerate(chars):
        nd = node(f'char_{"pct" if ch == "%" else "plus" if ch == "+" else "minus" if ch == "-" else "eq" if ch == "=" else "q" if ch == "?" else ch}', rt, ((i % 5) * .45 - .9, 0, (2 - i // 5) * .55 + .02))
        to_mesh(text(f'glyph{i}', ch, .45, (0, 0, 0), P(f'Digit{i % 5}', COLS[i % 5]), nd, .08))
        pop(nd, 'pop', .05 * i, .25)

# ------------------------------------------------------------ giant quote marks ('pop')
def quote_marks(rt):
    rest(0.7)
    for k, (x, rot) in enumerate(((-.45, 0), (.45, math.pi))):
        q = node(f'quote{k}', rt, (x, 0, .5)); q.rotation_euler = (0, rot, 0)
        for j in range(2):
            o = j * .22 - .11
            sphere(f'q_ball{k}{j}', .09, (o, 0, .05), P(f'Quote{k}', TEAL if k == 0 else MAG), q, 24, 12, (1, .6, 1))
            tube(f'q_tail{k}{j}', [Vector((o + .08, 0, .07)), Vector((o + .06, 0, .18)), Vector((o - .02, 0, .26))], .035, P(f'Quote{k}', TEAL if k == 0 else MAG), q, 10)
        pop(q, 'pop', .1 + k * .2, .3)

# ------------------------------------------------------------ VS badge ('clash': halves slam together)
def versus(rt):
    rest(0.9)
    for k, (s, col) in enumerate(((-1, TEAL), (1, MAG))):
        h = node(f'half{k}', rt, (s * 1.5, 0, .55))
        extrude_shape(f'half_mesh{k}', [(0, -.55), (s * .9, -.4), (s * .9, .4), (0, .55)] if s > 0 else [(s * .9, -.4), (0, -.55), (0, .55), (s * .9, .4)], .15, P(f'VsHalf{k}', col), h, bev=.02)
        clip(h, 'clash', 'location', [(0, (s * 1.5, 0, .55)), (.35, (s * .02, 0, .55)), (.42, (s * .08, 0, .55)), (.5, (s * .04, 0, .55))])
    vs = node('vs', rt, (0, -.12, .55))
    cyl('vs_disc', .32, .1, (0, 0, 0), P('VsDisc', GOLD), vs, 40, rot=(math.pi / 2, 0, 0))
    text('vs_txt', 'VS', .3, (0, -.06, -.1), P('Ink', INK), vs, .04)
    pop(vs, 'clash', .42, .25)
    burst = node('burst', rt, (0, .05, .55))
    for k in range(12):
        a = k * math.pi / 6
        box(f'ray{k}', (.05, .02, .35), (math.cos(a) * .55, 0, math.sin(a) * .55), mat('Ray', 0xffffff, 0, .4, emit=0xfff2c0, emit_s=3), burst).rotation_euler = (0, -a + math.pi / 2, 0)
    clip(burst, 'clash', 'scale', [(0, (0, 0, 0)), (.38, (0, 0, 0)), (.55, (1.3, 1.3, 1.3)), (.8, (0, 0, 0))])

# ------------------------------------------------------------ flow blocks ('flow': A -> B -> C highlight in turn)
def flow_blocks(rt):
    for k in range(3):
        x = -1.1 + k * 1.1
        b = node(f'block{k}', rt, (x, 0, .45))
        box(f'block_mesh{k}', (.7, .25, .5), (0, 0, 0), P(f'Flow{k}', COLS[k]), b, bev=.05)
        text(f'block_txt{k}', 'ABC'[k], .22, (0, -.13, -.08), P('Ink', PAPER), b, .01)
        clip(b, 'flow', 'scale', [(0, (1, 1, 1)), (.2 + k * .6, (1, 1, 1)), (.35 + k * .6, (1.18, 1.18, 1.18)), (.6 + k * .6, (1, 1, 1)), (2.2, (1, 1, 1))])
        if k < 2:
            ar = node(f'arrow{k}', rt, (x + .55, 0, .45))
            box(f'arrow_shaft{k}', (.22, .06, .05), (-.04, 0, 0), P('Arrow', INK), ar)
            extrude_shape(f'arrow_head{k}', [(.06, -.08), (.16, 0), (.06, .08)], .06, P('Arrow', INK), ar)
            clip(ar, 'flow', 'location', [(0, (x + .55, 0, .45)), (.45 + k * .6, (x + .55, 0, .45)), (.55 + k * .6, (x + .6, 0, .45)), (.65 + k * .6, (x + .55, 0, .45))])

# ------------------------------------------------------------ gauge meter ('sweep': needle swings low -> high)
def gauge(rt):
    rest(1.6)
    g = node('gauge', rt, (0, 0, .3))
    for k in range(5):
        a0 = math.pi - k * math.pi / 5; a1 = a0 - math.pi / 5 + .02
        wedge(f'band{k}', .45, .62, a1, a0, .1, P(f'Band{k}', (SKY, TEAL, GOLD, CORAL, MAG)[k]), g)
    box('gauge_base', (1.5, .3, .1), (0, 0, -.05), P('Stand', INK), g, bev=.03)
    nd = node('needle', g, (0, -.08, 0))
    extrude_shape('needle_mesh', [(-.03, -.06), (.03, -.06), (.006, .58), (-.006, .58)], .04, P('Needle', INK), nd)
    nd.rotation_euler = (0, -1.3, 0)
    sphere('needle_hub', .06, (0, -.08, 0), P('Hub', PAPER), g, 20, 10)
    clip(nd, 'sweep', 'rotation_euler', [(0, (0, -1.3, 0)), (1.2, (0, 1.4, 0)), (1.4, (0, 1.15, 0)), (1.6, (0, 1.3, 0))])

ASSETS = {'ka_info_pie_chart': pie_chart, 'ka_info_line_graph': line_graph, 'ka_info_venn': venn, 'ka_info_timeline': timeline,
          'ka_info_cycle': cycle_arrows, 'ka_info_seesaw': seesaw, 'ka_info_pyramid': pyramid, 'ka_info_digits': digits,
          'ka_info_quotes': quote_marks, 'ka_info_versus': versus, 'ka_info_flow': flow_blocks, 'ka_info_gauge': gauge}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
