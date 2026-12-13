"""Batch 22: Korean everyday rooms (cutaways: floor + back/side walls, open front -Y).
독서실 reading hall, PC방, 노래방, a bedroom and a 고시원 room.  run: python3 a_rooms2.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furn import *
from a_homekr import cloth, pillowish, sneaker

TEAL, MAG = 0x15aba4, 0xdb078f
def M_glow(name, col, s=6.0): return mat(name, col, 0, .4, emit=col, emit_s=s)
def floor(name, W, D, m, rt, uv=1.0, t=.06):
    f = box(name, (W, D, t), (0, 0, -t / 2), m, rt); uv_box(f, uv); return f
def M_glowscreen(name, col, s=2.5): return mat(name, col, 0, .15, emit=col, emit_s=s)

def gaming_chair(mb, x, y, rz, mi_body, mi_accent, mi_base):
    c, s = math.cos(rz), math.sin(rz)
    def P(dx, dy, z): return (x + dx * c - dy * s, y + dx * s + dy * c, z)
    mb.box((.52, .5, .1), P(0, 0, .48), mi_body, rz=rz)
    mb.box((.5, .1, .8), P(0, .24, .9), mi_body, rz=rz, rx=-.12)
    mb.box((.16, .11, .5), P(0, .23, .95), mi_accent, rz=rz, rx=-.12)
    for sx in (-1, 1): mb.box((.06, .3, .04), P(sx * .29, 0, .66), mi_base, rz=rz)
    mb.cyl(.03, .4, P(0, 0, .05), mi_base, 12)
    for k in range(5):
        a = k * 2 * math.pi / 5 + rz
        mb.box((.34, .04, .03), (x + math.cos(a) * .17, y + math.sin(a) * .17, .06), mi_base, rz=a)
        mb.cyl(.025, .03, (x + math.cos(a) * .33, y + math.sin(a) * .33, .0), mi_base, 10)

# ------------------------------------------------------------ 독서실 reading hall
def room_reading_hall(rt):
    W, D, H, t = 6.4, 6.0, 2.6, .12
    floor('floor', W, D, T('carpet_gray'), rt, 1.4)
    mb = MB()
    wall(mb, 'x', D / 2, -W / 2, W / 2, H, t, [], 0)
    wall(mb, 'y', -W / 2, -D / 2, D / 2, H, t, [], 0)
    wall(mb, 'y', W / 2, -D / 2, D / 2, H, t, [(-1.8, .9, 0, 2.1)], 0)
    baseboard(mb, W, D, 1)
    door_frame(mb, 'y', W / 2, -1.8, .9, 2.1, 1)
    mb.done('walls', [M_paint('WallWarmGray', 0xd9d4ca), M_fw()], rt, uv=1.0)
    door_leaf(rt, 'door', 'y', W / 2, -1.8, .9, 2.1, M_paint('DoorGray', 0xb9bcbf, .5), side=-1, swing=-1)
    # carrel rows: each desk has side panels, a front panel, an upper shelf with an LED bar
    d = MB(); ch = MB(); props = MB()
    rnd = random.Random(5)
    lit = []
    for row in range(3):
        y = 1.9 - row * 1.55
        for col in range(5):
            x = -2.3 + col * .95
            d.box((.9, .6, .03), (x, y, .74), 0)
            d.box((.9, .03, 1.25), (x, y + .3, .62), 1)
            for sx in (-1, 1): d.box((.025, .62, 1.25), (x + sx * .45, y, .62), 1)
            d.box((.86, .28, .02), (x, y + .15, 1.2), 0)
            d.box((.84, .26, .015), (x, y + .15, 1.18), 2)
            d.box((.86, .03, .25), (x, y + .02, 1.075), 1)
            # drawer unit
            d.box((.4, .5, .55), (x + .22, y + .02, .3), 3)
            d.box((.38, .01, .2), (x + .22, y - .23, .43), 4); d.box((.38, .01, .2), (x + .22, y - .23, .2), 4)
            chair(ch, x - .05, y - .55, math.pi + rnd.uniform(-.25, .25), 0, 1, style='modern')
            # occupied desks get books, notes, a pencil case, a cup
            if rnd.random() < .7:
                for b in range(rnd.randint(3, 7)):
                    props.box((.035 + rnd.random() * .02, .2, .26), (x - .38 + b * .05, y + .15, 1.33), b % 4)
                props.box((.3, .22, .015), (x - .05, y - .05, .763), 4, rz=rnd.uniform(-.2, .2))
                props.box((.2, .28, .012), (x - .25, y + .02, .763), 5, rz=rnd.uniform(-.3, .3))
                props.cyl(.035, .1, (x + .3, y - .15, .755), 6, 16)
                props.box((.18, .05, .04), (x + .05, y + .1, .775), 7, rz=rnd.uniform(-.4, .4))
                lit.append((x, y))
    d.done('carrels', [M_oak(), M_paint('CarrelPanel', 0xd8dcd6, .7), M_glow('CarrelLED', 0xfff1d6, 9), M_paint('DrawerWhite', 0xefeee9, .5),
                       M_paint('DrawerLine', 0xc9c6bd)], rt, uv=.8)
    ch.done('chairs', [M_fab('ChairFabric', 0x3d4f5c), M_steel()], rt, uv=0)
    props.done('desk_stuff', [mat('BookA', 0x3d6fa8, 0, .6), mat('BookB', 0xc94a3a, 0, .6), mat('BookC', 0xe0c050, 0, .6), mat('BookD', 0x4a8a5a, 0, .6),
                             mat('Paper', 0xf7f5ef, 0, .8), mat('OpenBookPage', 0xffffff, 0, .7, tex='page_text_col.jpg'), mat('Tumbler', 0x9fc8d8, .4, .3),
                             mat('PencilCase', MAG, 0, .5)], rt, uv=.3)
    # wall signs + clock
    box('sign', (1.2, .02, .3), (0, D / 2 - .07, 2.05), mat('SignBoard', 0x2f3a4a, 0, .5), rt)
    text('sign_txt', 'QUIET  ZONE', .12, (0, D / 2 - .085, 1.99), mat('SignInk', 0xffffff, 0, .4), rt, .002)
    cyl('clock', .17, .04, (2.0, D / 2 - .08, 2.0), mat('ClockFace', 0xf7f7f5, 0, .4), rt, 40, rot=(math.pi / 2, 0, 0))
    torus('clock_rim', .17, .012, (2.0, D / 2 - .1, 2.0), M_fd(), rt, 40, 8, rot=(math.pi / 2, 0, 0))
    box('clock_h', (.012, .004, .09), (2.0, D / 2 - .105, 2.04), M_fd(), rt, rot=(0, .6, 0))
    box('clock_m', (.008, .004, .13), (2.0, D / 2 - .107, 2.06), M_fd(), rt, rot=(0, -1.2, 0))
    # ceiling light panels hanging just below the cutaway top
    for k in range(3):
        box(f'ceiling_panel{k}', (.6, .6, .03), (-1.2 + k * 1.6, .3, H - .02), M_glow('PanelLight', 0xf4f8ff, 5), rt)

# ------------------------------------------------------------ PC방
def room_pcbang(rt):
    W, D, H, t = 7.6, 6.0, 2.7, .12
    floor('floor', W, D, mat('PcFloor', 0x2a2d33, 0, .45, tex='tile_checker_col.jpg', ntex='tile_checker_nrm.jpg', nstr=.3), rt, .4)
    mb = MB()
    wall(mb, 'x', D / 2, -W / 2, W / 2, H, t, [], 0)
    wall(mb, 'y', -W / 2, -D / 2, D / 2, H, t, [], 0)
    wall(mb, 'y', W / 2, -D / 2, D / 2, H, t, [], 0)
    baseboard(mb, W, D, 1)
    mb.done('walls', [M_paint('WallCharcoal', 0x24272d, .7), M_paint('Skirting', 0x15171a)], rt, uv=1.0)
    # LED strips along the walls
    for z in (.1, 2.5):
        box(f'led_back{z}', (W - .3, .02, .02), (0, D / 2 - .07, z), M_glow('LedPurple', 0x8a4dff, 8), rt)
        for s in (-1, 1): box(f'led_side{s}{z}', (.02, D - .3, .02), (s * (W / 2 - .07), 0, z), M_glow('LedTeal', TEAL, 8), rt)
    dk = MB(); ch = MB(); kb = MB()
    cols = [0x3a7cff, 0xff4d8d, 0x2ee6a6, 0xffb02e, 0x9a6bff]
    rnd = random.Random(7)
    k = 0
    for row, (y, face) in enumerate(((1.5, 1), (.75, -1), (-1.0, 1), (-1.75, -1))):
        for c in range(7):
            x = -3.0 + c * .9
            dk.box((.86, .7, .03), (x, y, .74), 0)
            dk.box((.86, .03, .3), (x, y + face * .36, .89), 1)
            for sx in (-1, 1): dk.box((.03, .7, .74), (x + sx * .43, y, .37), 1)
            # monitor with stand
            dk.box((.62, .05, .37), (x, y + face * .2, 1.07), 2)
            dk.box((.06, .06, .2), (x, y + face * .25, .85), 2)
            dk.box((.22, .16, .015), (x, y + face * .22, .76), 2)
            kb.box((.44, .14, .02), (x - .05, y - face * .05, .765), 0)
            kb.box((.42, .005, .006), (x - .05, y - face * .12, .758), 1 + (k % 3))
            kb.box((.07, .11, .03), (x + .28, y - face * .05, .77), 0)
            kb.box((.3, .25, .003), (x + .2, y - face * .05, .757), 4)
            # headset on a hook
            kb.box((.18, .03, .16), (x + .38, y + face * .1, 1.0), 0)
            gaming_chair(ch, x, y - face * .62, 0 if face > 0 else math.pi, 0, 1 + (k % 2), 3)
            # screen as its own object so it can glow / take a video texture
            scr = screen_plane(f'screen{k}', .58, .33, (x, y + face * .2 - face * .027, 1.07), rt, rot=(0, 0, 0 if face > 0 else math.pi))
            scr.data.materials[0] = M_glowscreen(f'GameScreen{k % 5}', cols[k % 5]) if rnd.random() < .85 else M_screen()
            k += 1
    dk.done('desks', [mat('DeskBlack', 0x1b1d21, 0, .5), mat('DeskPanel', 0x2b2e34, 0, .6), mat('MonitorBlack', 0x0e0f12, .2, .35)], rt, uv=0)
    kb.done('peripherals', [mat('KbBlack', 0x15171a, .2, .4), M_glow('RgbA', 0xff3d7f, 6), M_glow('RgbB', 0x3dd2ff, 6), M_glow('RgbC', 0x8aff3d, 6),
                            mat('MousePad', 0x22252a, 0, .9)], rt, uv=0)
    ch.done('gaming_chairs', [mat('ChairBlackPU', 0x1b1c20, 0, .45, coat=.3), mat('ChairRedPU', 0xc8202a, 0, .4, coat=.3), mat('ChairTealPU', TEAL, 0, .4, coat=.3),
                              mat('ChairBase', 0x2a2b2f, .6, .35)], rt, uv=0)
    # counter + neon sign
    box('counter', (1.6, .6, 1.05), (W / 2 - 1.1, -D / 2 + .55, .525), mat('CounterWhite', 0xf2f2f0, 0, .3, coat=.5), rt, bev=.02)
    box('counter_top', (1.7, .66, .04), (W / 2 - 1.1, -D / 2 + .55, 1.07), mat('CounterTop', 0x1b1d21, .3, .3), rt)
    text('neon_pc', 'PC  ZONE', .35, (0, D / 2 - .08, 1.75), M_glow('NeonPink', 0xff3d9a, 10), rt, .02)
    for k in range(4):
        cyl(f'ceiling_ring{k}', .4, .03, (-2.4 + k * 1.6, 0, H - .05), M_glow('RingLight', 0x8a4dff, 5), rt, 40)

# ------------------------------------------------------------ 노래방
def room_noraebang(rt):
    W, D, H, t = 4.2, 3.8, 2.5, .12
    floor('floor', W, D, mat('NbFloor', 0x3a2a40, 0, .35, coat=.6), rt, .5)
    mb = MB()
    wall(mb, 'x', D / 2, -W / 2, W / 2, H, t, [], 0)
    wall(mb, 'y', -W / 2, -D / 2, D / 2, H, t, [], 0)
    wall(mb, 'y', W / 2, -D / 2, D / 2, H, t, [(-1.2, .8, 0, 2.0)], 0)
    door_frame(mb, 'y', W / 2, -1.2, .8, 2.0, 1)
    mb.done('walls', [mat('NbWall', 0x2a1f3a, 0, .6, ntex='fabric_gray_nrm.jpg', nstr=.4), M_fd()], rt, uv=1.0)
    # wall stripes
    for k in range(9):
        box(f'stripe{k}', (.03, .02, 1.6), (-1.8 + k * .45, D / 2 - .07, 1.3), M_glow(f'Stripe{k % 3}', (0xff3d9a, 0x3dd2ff, 0xffd23d)[k % 3], 4), rt)
    # big TV with lyrics (Screen material)
    box('tv', (1.7, .08, 1.0), (0, D / 2 - .12, 1.35), mat('TvBlack', 0x0e0f12, .2, .3), rt, bev=.01)
    scr = screen_plane('tv_screen', 1.6, .9, (0, D / 2 - .165, 1.35), rt)
    scr.data.materials[0] = mat('Screen', 0x2a4a8a, 0, .2, emit=0x2a4a8a, emit_s=1.5)
    text('lyrics1', 'KURO  ~  ♪', .1, (0, D / 2 - .17, 1.42), M_glow('LyricWhite', 0xffffff, 4), rt, .002)
    text('lyrics2', 'sing it once more', .07, (0, D / 2 - .17, 1.25), M_glow('LyricCyan', 0x3dd2ff, 5), rt, .002)
    box('song_book_stand', (.6, .3, .7), (1.5, D / 2 - .3, .35), mat('Cabinet', 0x1b1d21, 0, .4), rt, bev=.01)
    # U sofa (vinyl) + table
    V = mat('VinylRed', 0xb01e3a, 0, .3, coat=.6)
    s = MB()
    s.box((.6, 2.6, .42), (-W / 2 + .4, -.3, .21), 0); s.box((.2, 2.6, .5), (-W / 2 + .17, -.3, .65), 0)
    s.box((2.4, .6, .42), (-.6, -D / 2 + .45, .21), 0); s.box((2.4, .2, .5), (-.6, -D / 2 + .22, .65), 0)
    s.done('sofa', [V], rt, uv=0, bev=.04)
    box('table', (1.4, .7, .05), (-.4, -.2, .48), mat('TableGlass', 0x111214, .2, .05, coat=1), rt, bev=.01)
    box('table_base', (1.2, .5, .46), (-.4, -.2, .23), mat('Cabinet', 0x1b1d21, 0, .4), rt, bev=.01)
    # mics, tambourine, remote, drinks
    for k, (x, col) in enumerate(((-.7, 0xc8ccd1), (-.45, 0x1b1d21))):
        g = bpy.data.objects.new(f'mic{k}', None); link(g, rt); g.location = (x, -.15, .505); g.rotation_euler = (0, math.pi / 2, .3 * k)
        cyl(f'mic{k}_body', .018, .18, (0, 0, 0), mat(f'Mic{k}', col, .6, .3), g, 20, r2=.014)
        sphere(f'mic{k}_head', .03, (0, 0, .2), mat('MicMesh', 0x9aa0a6, 1, .5), g, 20, 12)
    torus('tambourine', .1, .018, (.05, -.05, .52), mat('Tambourine', 0xffd23d, 0, .4), rt, 32, 10)
    for k in range(5):
        a = k * 2 * math.pi / 5
        cyl(f'jingle{k}', .02, .006, (.05 + math.cos(a) * .1, -.05 + math.sin(a) * .1, .535), M_steel(), rt, 12)
    box('remote', (.06, .2, .02), (-.1, -.35, .515), mat('Remote', 0xf2f2f0, 0, .4), rt, bev=.006)
    for k in range(3): cyl(f'can{k}', .033, .12, (-.9 + k * .09, -.4, .505), mat(f'Can{k}', (0x2ee6a6, 0xff4d8d, 0xffb02e)[k], .7, .3), rt, 20)
    # mirror ball + spot beams
    ball = bpy.data.objects.new('mirror_ball', None); link(ball, rt); ball.location = (0, 0, H - .35)
    cyl('ball_chain', .004, .3, (0, 0, .05), M_steel(), ball, 6)
    b = sphere('ball', .16, (0, 0, 0), mat('MirrorTiles', 0xe8eaec, 1, .08), ball, 24, 12); shade(b, False)
    clip(ball, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (6, (0, 0, 2 * math.pi))], linear=True)
    for k, (col, ang) in enumerate(((0xff3d9a, .6), (0x3dd2ff, -.6), (0xffd23d, 2.2))):
        pv = bpy.data.objects.new(f'spot{k}', None); link(pv, rt); pv.location = (math.cos(ang) * 1.6, math.sin(ang) * 1.2, H - .1)
        bmat = mat(f'Beam{k}', col, 0, 1, emit=col, emit_s=1.4, tex='beam_grad.png', tex_alpha=True, double=True)
        for j in range(4):
            a = j * math.pi / 4; c, sn = math.cos(a), math.sin(a)
            q = mesh_obj(f'beam{k}_{j}', [(-.03 * c, -.03 * sn, -.1), (.03 * c, .03 * sn, -.1), (.35 * c, .35 * sn, -1.9), (-.35 * c, -.35 * sn, -1.9)], [(0, 1, 2, 3)], bmat, pv)
            uvl = q.data.uv_layers.new()
            for li, uvv in zip(range(4), ((0, 1), (1, 1), (1, 0), (0, 0))): uvl.data[li].uv = uvv
        cyl(f'spot_can{k}', .06, .12, (0, 0, -.06), mat('SpotCan', 0x1b1d21, .4, .4), pv, 16)
        clip(pv, 'party', 'rotation_euler', [(0, (.4, 0, 0)), (1.5, (0, .4, 0)), (3, (-.4, 0, 0)), (4.5, (0, -.4, 0)), (6, (.4, 0, 0))])
    door_leaf(rt, 'door', 'y', W / 2, -1.2, .8, 2.0, mat('DoorGlassFrame', 0x1b1d21, .3, .4), side=-1, swing=-1)

# ------------------------------------------------------------ bedroom
def room_bedroom(rt):
    W, D, H, t = 3.8, 4.0, 2.4, .12
    floor('floor', W, D, M_oak(), rt, 1.2)
    mb = MB()
    wall(mb, 'x', D / 2, -W / 2, W / 2, H, t, [(.7, 1.4, .9, 1.2)], 0)
    wall(mb, 'y', -W / 2, -D / 2, D / 2, H, t, [], 0)
    wall(mb, 'y', W / 2, -D / 2, D / 2, H, t, [(-1.3, .85, 0, 2.05)], 0)
    baseboard(mb, W, D, 1)
    door_frame(mb, 'y', W / 2, -1.3, .85, 2.05, 1)
    mb.done('walls', [M_paint('WallPaleBlue', 0xdfe6ea), M_fw()], rt, uv=1.0)
    w = MB(); window(w, 'x', D / 2, .7, 1.4, .9, 1.2, 0, 1)
    w.done('window', [mat('DaySky', 0xbfe0ff, 0, .1, emit=0xcfe8ff, emit_s=2.0), M_fw()], rt, uv=0)
    cur = M_fab('CurtainSage', 0xa9bba0)
    cyl('curtain_rod', .012, 1.9, (-.25, D / 2 - .14, 2.2), M_steel(), rt, 12, rot=(0, math.pi / 2, 0))
    curtain('curtain_l', .4, 2.1, cur, rt, (-.15, D / 2 - .16, .08))
    curtain('curtain_r', .4, 2.1, cur, rt, (1.55, D / 2 - .16, .08))
    door_leaf(rt, 'door', 'y', W / 2, -1.3, .85, 2.05, M_paint('DoorWhite', 0xf1efe9, .45), side=-1, swing=-1)
    # bed against the left wall
    O = M_oak()
    box('bed_frame', (1.2, 2.05, .3), (-W / 2 + .7, .8, .15), O, rt, bev=.01)
    box('headboard', (1.2, .06, .55), (-W / 2 + .7, 1.8, .55), O, rt, bev=.01)
    pillowish('mattress', (1.12, 1.98, .2), (-W / 2 + .7, .8, .4), M_fab('MattressWhite', 0xf2f0ea), rt, puff=.15)
    cloth('duvet', 1.3, 1.5, M_fab('DuvetGray', 0x9aa3ad), rt, (-W / 2 + .7, .5, .53), plane='xy', amp=.03, freq=3, seed=3, nx=26, ny=30, droop=.18, thick=.02)
    pillowish('pillow', (.6, .38, .13), (-W / 2 + .7, 1.55, .56), M_fab('PillowWhite', 0xf6f4ef), rt, puff=.45)
    # desk + monitor + chair on the right
    dsk = MB(); table(dsk, 1.2, 1.55, 1.2, .6, .74, 0, 1)
    chair(dsk, 1.2, 1.0, math.pi, 2, 1)
    dsk.done('desk', [O, M_steel(), M_fab('ChairFabric', 0x3d4f5c)], rt, uv=.8)
    box('monitor', (.6, .04, .36), (1.2, 1.7, 1.05), mat('MonitorBlack', 0x0e0f12, .2, .35), rt, bev=.008)
    screen_plane('monitor_screen', .56, .32, (1.2, 1.678, 1.05), rt)
    box('monitor_stand', (.06, .06, .18), (1.2, 1.72, .83), mat('MonitorBlack', 0x0e0f12, .2, .35), rt)
    box('keyboard', (.4, .13, .02), (1.15, 1.45, .75), mat('KbWhite', 0xf2f2f0, 0, .4), rt, bev=.004)
    lathe('desk_lamp', [(0, 0), (.07, 0), (.07, .015), (.01, .02), (.01, .35), (0, .35)], (1.7, 1.6, .74), M_fd(), rt, 24)
    lathe('lamp_shade', [(.02, 0), (.09, -.08), (0, -.08)], (1.7, 1.55, 1.12), mat('LampShadeW', 0xf4f1ea, 0, .6, double=True), rt, 24, close_bot=False)
    sphere('lamp_bulb', .03, (1.7, 1.55, 1.07), M_glow('WarmBulb', 0xffd9a0, 10), rt, 12, 8)
    # wardrobe, shelf, posters, rug, laundry basket
    box('wardrobe', (1.0, .58, 2.1), (W / 2 - .55, -.4, 1.05), M_paint('WardrobeWhite', 0xf3f1ec, .5), rt, bev=.01)
    for s in (-1, 1): box(f'wardrobe_handle{s}', (.015, .02, .3), (W / 2 - .55 + s * .03, -.7, 1.1), M_steel(), rt)
    box('wall_shelf', (.9, .22, .025), (1.2, 1.88, 1.55), O, rt)
    rnd = random.Random(9)
    for k in range(9):
        box(f'shelf_book{k}', (.03 + rnd.random() * .02, .17, .2 + rnd.random() * .06), (.85 + k * .045, 1.88, 1.67), mat(f'ShelfBook{k % 4}', (0x3d6fa8, 0xc94a3a, 0xe0c050, 0x4a8a5a)[k % 4], 0, .6), rt)
    for k, (x, col) in enumerate(((-.6, TEAL), (-1.15, MAG))):
        box(f'poster_frame{k}', (.42, .02, .58), (x, D / 2 - .07, 1.55), M_fd(), rt)
        box(f'poster{k}', (.38, .01, .54), (x, D / 2 - .085, 1.55), mat(f'Poster{k}', col, 0, .6), rt)
        text(f'poster_txt{k}', 'KURO', .07, (x, D / 2 - .092, 1.5), mat('PosterInk', 0xffffff, 0, .5), rt, .001)
    cyl('rug', .8, .012, (.3, .2, 0), M_fab('RugCream', 0xe9e1cf), rt, 64)
    sneaker('floor_sneaker_l', rt, (.5, -1.4, 0), .3, 0xf2f2f0); sneaker('floor_sneaker_r', rt, (.65, -1.45, 0), -.1, 0xf2f2f0)

# ------------------------------------------------------------ 고시원 room
def room_gosiwon(rt):
    W, D, H, t = 1.9, 3.0, 2.3, .1
    floor('floor', W, D, mat('VinylFloor', 0xffffff, 0, .5, tex='wood_pine_col.jpg', ntex='wood_pine_nrm.jpg', nstr=.3), rt, .8)
    mb = MB()
    wall(mb, 'x', D / 2, -W / 2, W / 2, H, t, [(.2, .55, 1.2, .55)], 0)
    wall(mb, 'y', -W / 2, -D / 2, D / 2, H, t, [], 0)
    wall(mb, 'y', W / 2, -D / 2, D / 2, H, t, [], 0)
    baseboard(mb, W, D, 1)
    mb.done('walls', [M_paint('WallPaper', 0xf0ebdf), M_fw()], rt, uv=1.0)
    w = MB(); window(w, 'x', D / 2, .2, .55, 1.2, .55, 0, 1, mull=False)
    w.done('window', [mat('NightWindow', 0x0d1830, 0, .1, emit=0x1b2a55, emit_s=.8, coat=1), M_fw()], rt, uv=0)
    # narrow bed with a shelf above
    O = M_oak()
    box('bed', (.82, 1.95, .38), (-W / 2 + .46, .45, .19), O, rt, bev=.008)
    pillowish('mattress', (.78, 1.9, .12), (-W / 2 + .46, .45, .44), M_fab('MattressBlue', 0xb9c7d6), rt, puff=.15)
    cloth('blanket', .9, 1.1, M_fab('BlanketCheck', 0xd9a7a0), rt, (-W / 2 + .46, .2, .51), plane='xy', amp=.025, freq=3.5, seed=8, nx=18, ny=22, droop=.1, thick=.015)
    pillowish('pillow', (.5, .3, .1), (-W / 2 + .46, 1.25, .54), M_fab('PillowWhite', 0xf6f4ef), rt, puff=.45)
    box('upper_shelf', (.84, .28, .03), (-W / 2 + .46, .2, 1.65), O, rt)
    for k in range(6): box(f'shelf_item{k}', (.1, .2, .14 + (k % 3) * .04), (-W / 2 + .14 + k * .12, .2, 1.74), mat(f'ShelfBox{k % 3}', (0xe0c050, 0x3d6fa8, 0xf2f2f0)[k % 3], 0, .6), rt)
    # desk at the window, mini fridge, hangers
    box('desk', (.9, .5, .03), (W / 2 - .48, D / 2 - .3, .74), O, rt)
    box('desk_side', (.03, .5, .74), (W / 2 - .05, D / 2 - .3, .37), O, rt)
    box('mini_fridge', (.45, .45, .5), (W / 2 - .3, -.6, .25), mat('FridgeWhite', 0xeeeeea, 0, .3), rt, bev=.02)
    box('microwave', (.42, .32, .24), (W / 2 - .3, -.6, .62), mat('MicrowaveBlack', 0x1b1d21, .2, .35), rt, bev=.01)
    box('laptop_base', (.32, .22, .015), (W / 2 - .5, D / 2 - .35, .763), mat('LaptopAlu', 0xc9ccd0, .8, .3), rt, bev=.004)
    box('laptop_lid', (.32, .01, .21), (W / 2 - .5, D / 2 - .245, .87), mat('LaptopAlu', 0xc9ccd0, .8, .3), rt, rot=(-.25, 0, 0))
    cyl('cup_noodle', .045, .1, (W / 2 - .2, D / 2 - .35, .755), mat('CupNoodle', 0xf2f0ea, 0, .5), rt, 24, r2=.04)
    tube('hanger_rod', [Vector((W / 2 - .3, -1.45, 1.8)), Vector((W / 2 - .3, -.95, 1.8))], .01, M_steel(), rt, 8)
    for s_ in (-1.45, -.95): tube(f'rod_bracket{s_}', [Vector((W / 2 - .3, s_, 1.8)), Vector((W / 2 - .05, s_, 1.8))], .008, M_steel(), rt, 6)
    for k in range(3):
        y = -1.38 + k * .16
        tube(f'hanger{k}', [Vector((W / 2 - .5, y, 1.7)), Vector((W / 2 - .3, y, 1.77)), Vector((W / 2 - .1, y, 1.7))], .004, M_steel(), rt, 6)
        cloth(f'hung_shirt{k}', .44, .7, M_fab(f'Shirt{k}', (0x2f3a4a, 0xf2f0ea, 0x6f8fa8)[k]), rt, (W / 2 - .3, y, 1.0), plane='xz', amp=.01, nx=10, ny=14, thick=.004)
    sphere('ceiling_bulb', .05, (0, 0, H - .1), M_glow('FluoBulb', 0xf4f8ff, 8), rt, 16, 8)

ASSETS = {'ka_room_reading_hall': room_reading_hall, 'ka_room_pcbang': room_pcbang, 'ka_room_noraebang': room_noraebang,
          'ka_room_bedroom': room_bedroom, 'ka_room_gosiwon': room_gosiwon}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
