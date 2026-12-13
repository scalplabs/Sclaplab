"""Batch 43: games & play, with metaphor-ready motion: baduk board, yut sticks, claw machine, arcade cabinet, slot machine,
gacha capsule machine, house of cards (collapse), roulette, basketball hoop, Jenga tower (pull/fall), treadmill, ping-pong table.
run: python3 a_games.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector, Matrix
from a_buildings import M_steel
from a_meta2 import M_glow, M_wood, M_dark_wood, M_brass

TEAL, MAG = 0x15aba4, 0xdb078f
def node(name, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); link(o, parent); o.location = loc; o.rotation_euler = rot; return o
def cyck(dur, vals):
    n = len(vals); return [(dur * i / n, vals[i]) for i in range(n)] + [(dur, vals[0])]
def M_plastic(name, col): return mat(name, col, 0, .35, coat=.3)
def M_glass(): return mat('ClearGlass', 0xeef6ff, 0, .03, alpha=.18, ior=1.5)
def M_black(): return mat('CabBlack', 0x17181b, .2, .4)

# ------------------------------------------------------------ baduk (go) board on legs, bowls, stones being placed ('place')
def baduk(rt):
    wood = mat('Kaya', 0xe0b56a, 0, .45, coat=.3)
    box('goban', (.45, .48, .15), (0, 0, .26), wood, rt, bev=.006)
    for sx in (-1, 1):
        for sy in (-1, 1): lathe(f'leg{sx}{sy}', [(0, 0), (.045, 0), (.06, .05), (.035, .1), (.05, .14), (0, .14)], (sx * .15, sy * .16, .04), wood, rt, 16)
    line = mat('GoLine', 0x1a1a1a, 0, .8); N = 19; S = .42 / (N - 1)
    for i in range(N):
        box(f'gx{i}', (.42, .0012, .0006), (0, -.22 + i * .44 / 18, .3355), line, rt)
        box(f'gy{i}', (.0012, .44, .0006), (-.21 + i * S, 0, .3355), line, rt)
    for i in (3, 9, 15):
        for j in (3, 9, 15): cyl(f'hoshi{i}{j}', .003, .0008, (-.21 + i * S, -.22 + j * .44 / 18, .3355), line, rt, 8)
    bk = mat('StoneBlack', 0x111111, 0, .25, coat=.6); wh = mat('StoneWhite', 0xf2f0ea, 0, .3, coat=.6)
    rnd = random.Random(19); used = set()
    for k in range(34):
        while True:
            i, j = rnd.randint(2, 16), rnd.randint(2, 16)
            if (i, j) not in used: used.add((i, j)); break
        sphere(f'stone{k}', .011, (-.21 + i * S, -.22 + j * .44 / 18, .3395), bk if k % 2 else wh, rt, 16, 8, (1, 1, .38))
    for sx, m, nm in ((-1, bk, 'black'), (1, wh, 'white')):
        lathe(f'bowl_{nm}', [(0, 0), (.06, 0), (.08, .03), (.075, .07), (.05, .085), (0, .085)], (sx * .36, -.05, 0), mat('BowlWood', 0x6a3f22, 0, .4, coat=.4), rt, 32)
        for k in range(6): sphere(f'bowl_stone_{nm}{k}', .011, (sx * .36 + math.cos(k) * .025, -.05 + math.sin(k) * .025, .088), m, rt, 12, 6, (1, 1, .38))
    mv = node('move', rt, (.6, -.3, .6))
    sphere('moving_stone', .011, (0, 0, 0), bk, mv, 16, 8, (1, 1, .38))
    tx, ty = -.21 + 10 * S, -.22 + 11 * .44 / 18
    clip(mv, 'place', 'location', [(0, (.36 * -1, -.05, .1)), (.5, (-.1, 0, .45)), (1.0, (tx, ty, .36)), (1.15, (tx, ty, .3395)), (2.0, (tx, ty, .3395))])
    rest(2.0)

# ------------------------------------------------------------ yut sticks tossed onto a mat ('toss')
def yut(rt):
    box('mat', (1.2, 1.2, .01), (0, 0, .005), mat('Mat', 0xa8352a, 0, .9), rt)
    torus('mat_border', .55, .012, (0, 0, .012), mat('MatGold', 0xd6a73a, 0, .6), rt, 4, 4).rotation_euler = (0, 0, math.pi / 4)
    flat = mat('YutFlat', 0xe8cf9e, 0, .6); back = mat('YutBack', 0x8c5a30, 0, .55)
    ends = [((-.25, -.1, .02), 0, .3), ((-.05, .15, .02), 1, -.4), ((.15, -.05, .02), 0, 1.2), ((.3, .2, .02), 0, -.9)]
    for k, (p, flip, yaw) in enumerate(ends):
        s = node(f'yut{k}', rt)
        o = cyl(f'stick{k}', .03, .24, (0, 0, -.12), back, s, 16, rot=(0, 0, 0)); o.scale = (1, .55, 1)
        box(f'stick_face{k}', (.058, .002, .24), (0, -.017, 0), flat, s)
        for x in (-.06, 0, .06): box(f'mark{k}{x}', (.04, .003, .006), (0, -.018, x), mat('YutMark', 0x222222, 0, .7), s)
        end_rot = (math.pi / 2 + (math.pi if flip else 0), 0, yaw)
        s.location = p; s.rotation_euler = end_rot
        clip(s, 'toss', 'location', [(0, (0, -.7, .3)), (.25, (p[0] * .5, -.2, 1.1 + k * .1)), (.75, p), (.85, (p[0], p[1], .05)), (.95, p), (2.0, p)])
        clip(s, 'toss', 'rotation_euler', [(0, (0, 0, 0)), (.75, (end_rot[0] + 4 * math.pi, k * 1.3, end_rot[2] + 2 * math.pi)), (.95, end_rot), (2.0, end_rot)])
    rest(2.0)

# ------------------------------------------------------------ claw machine: glass box, plush pile, claw descends & grabs ('grab')
def claw_machine(rt):
    pink = M_plastic('ClawPink', 0xff6fae); blk = M_black()
    box('cab_base', (.9, .9, .9), (0, 0, .45), pink, rt, bev=.03)
    box('chute', (.25, .05, .25), (.25, -.46, .6), blk, rt)
    box('panel', (.9, .25, .06), (0, -.55, .88), pink, rt).rotation_euler = (.3, 0, 0)
    cyl('stick', .012, .1, (-.15, -.58, .92), M_steel(), rt, 8)
    sphere('stick_ball', .03, (-.15, -.58, 1.02), M_plastic('BallRed', 0xe02020), rt, 12, 8)
    for k in range(2): cyl(f'button{k}', .03, .02, (.1 + k * .1, -.58, .91), M_glow(f'BtnG{k}', 0x30e070 if k else 0xffc000, 2), rt, 16)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'pillar{sx}{sy}', (.05, .05, 1.0), (sx * .425, sy * .425, 1.4), pink, rt)
    for sx in (-1, 1): box(f'glass_x{sx}', (.01, .8, 1.0), (sx * .425, 0, 1.4), M_glass(), rt)
    for sy in (-1, 1): box(f'glass_y{sy}', (.8, .01, 1.0), (0, sy * .425, 1.4), M_glass(), rt)
    box('roof', (.95, .95, .2), (0, 0, 2.0), pink, rt, bev=.03)
    box('marquee', (.8, .02, .14), (0, -.48, 2.0), M_glow('Marquee', 0xfff1a0, 3), rt)
    text('marquee_text', 'CATCH!', .09, (0, -.495, 1.97), mat('MarqueeInk', MAG, 0, .5), rt)
    rnd = random.Random(4); cols = [0xffd34d, 0x8fd3ff, 0xb3f28a, 0xffb0d0, 0xc9a3ff]
    for k in range(18):
        x, y = rnd.uniform(-.32, .32), rnd.uniform(-.32, .32); c = cols[k % 5]
        if x > .1 and y < -.15: continue
        sphere(f'plush{k}', .08, (x, y, .98 + rnd.uniform(0, .1)), mat(f'Plush{k % 5}', c, 0, .95), rt, 14, 8, (1, 1, .85))
    target = (-.1, .05, 1.0)
    pr = node('prize', rt, target)
    sphere('prize_body', .085, (0, 0, .0), mat('PrizeBear', 0xc68b52, 0, .95), pr, 16, 10)
    sphere('prize_head', .06, (0, 0, .11), mat('PrizeBear', 0xc68b52, 0, .95), pr, 16, 10)
    for sx in (-1, 1): sphere(f'prize_ear{sx}', .022, (sx * .04, 0, .16), mat('PrizeBear', 0xc68b52, 0, .95), pr, 10, 6)
    gan = node('gantry', rt, (.25, -.25, 1.85))
    cyl('carriage', .04, .05, (0, 0, 0), M_steel(), gan, 12)
    cab = node('cable', gan)
    cyl('cable_line', .004, .6, (0, 0, -.6), mat('Cable', 0x222222, 0, .5), cab, 6)
    cl = node('claw', gan, (0, 0, -.6))
    cyl('claw_hub', .035, .05, (0, 0, -.05), M_steel(), cl, 12)
    fingers = []
    for k in range(3):
        f = node(f'finger{k}', cl, (math.cos(k * 2.094) * .03, math.sin(k * 2.094) * .03, -.05), (0, 0, k * 2.094))
        tube(f'finger_wire{k}', [(0, 0, 0), (.06, 0, -.06), (.05, 0, -.14), (.02, 0, -.17)], .007, M_steel(), f, 6)
        fingers.append(f)
    tz = target[2] + .27 - 1.85
    clip(gan, 'grab', 'location', [(0, (.25, -.25, 1.85)), (1.0, (target[0], target[1], 1.85)), (3.0, (target[0], target[1], 1.85)), (4.0, (.25, -.35, 1.85)), (5.0, (.25, -.35, 1.85))])
    clip(cl, 'grab', 'location', [(0, (0, 0, -.6)), (1.0, (0, 0, -.6)), (1.8, (0, 0, tz)), (2.2, (0, 0, tz)), (3.0, (0, 0, -.6)), (5.0, (0, 0, -.6))])
    clip(cab, 'grab', 'scale', [(0, (1, 1, 1)), (1.0, (1, 1, 1)), (1.8, (1, 1, -tz / .6)), (2.2, (1, 1, -tz / .6)), (3.0, (1, 1, 1)), (5.0, (1, 1, 1))])
    for k, f in enumerate(fingers):
        r0 = (0, 0, k * 2.094); r1 = (0, .5, k * 2.094)
        clip(f, 'grab', 'rotation_euler', [(0, r0), (1.9, r0), (2.15, r1), (4.2, r1), (4.4, r0), (5.0, r0)])
    clip(pr, 'grab', 'location', [(0, target), (2.2, target), (3.0, (target[0], target[1], target[2] + .6 + .0)), (4.0, (.25, -.35, 1.6)), (4.5, (.25, -.35, 1.6)), (4.9, (.25, -.35, .7)), (5.0, (.25, -.35, .7))])
    rest(0)

# ------------------------------------------------------------ arcade cabinet with glowing screen, buttons ('attract')
def arcade_cabinet(rt):
    body = M_plastic('ArcadeBody', 0x2b2f8f); blk = M_black()
    prof = [(0, 0), (.62, 0), (.62, .85), (.42, 1.0), (.3, 1.05), (.34, 1.62), (.55, 1.72), (.6, 1.9), (0, 1.9)]
    o = extrude_shape('cabinet', [(.31 - y, z) for (y, z) in prof], .7, body, rt); o.rotation_euler = (0, 0, math.pi / 2)
    for sx in (-1, 1):
        box(f'side_art{sx}', (.005, .5, .6), (sx * .352, .05, 1.2), mat('SideArt', MAG, 0, .5), rt)
    scr = node('screen', rt, (0, -.04, 1.33), (-.2, 0, 0))
    box('bezel', (.6, .03, .46), (0, 0, 0), blk, scr)
    box('crt', (.5, .01, .38), (0, -.016, 0), M_glow('ArcadeScreen', 0x1b1b5a, 1.5), scr)
    rnd = random.Random(1); invs = []
    for k in range(12):
        iv = box(f'invader{k}', (.03, .004, .022), (-.18 + (k % 6) * .07, -.022, .1 - (k // 6) * .06), M_glow(f'Inv{k % 3}', [0x40ff80, 0xff4080, 0x40c0ff][k % 3], 4), scr)
        invs.append(iv)
    ship = box('player_ship', (.04, .004, .02), (0, -.022, -.14), M_glow('Ship', 0xffffff, 4), scr)
    clip(ship, 'attract', 'location', cyck(2, [(-.15, -.022, -.14), (.15, -.022, -.14)]))
    for iv in invs:
        x, y, z = iv.location
        clip(iv, 'attract', 'location', cyck(2, [(x - .03, y, z), (x + .03, y, z - .01)]))
    box('marquee', (.6, .1, .14), (0, -.2, 1.82), M_glow('ArcadeMarquee', 0xffb020, 3), rt).rotation_euler = (.15, 0, 0)
    text('marquee_txt', 'KURO', .08, (0, -.26, 1.79), mat('MarqueeInk2', 0x2b2f8f, 0, .5), rt)
    box('control_deck', (.66, .3, .04), (0, -.42, .93), blk, rt).rotation_euler = (.25, 0, 0)
    cyl('joy', .01, .08, (-.15, -.45, .95), M_steel(), rt, 8)
    sphere('joy_ball', .025, (-.15, -.45, 1.04), M_plastic('JoyRed', 0xe02020), rt, 12, 8)
    for k in range(4): cyl(f'abtn{k}', .02, .02, (.02 + (k % 2) * .07, -.42 - (k // 2) * .06, .955), M_plastic(f'ABtn{k}', [0xffd000, 0x00c0ff, 0xff4060, 0x40e080][k]), rt, 16)
    box('coin_door', (.2, .01, .25), (0, -.56, .5), M_steel(), rt)
    for k in range(2): box(f'coin_slot{k}', (.02, .012, .05), (-.05 + k * .1, -.566, .55), M_glow('CoinSlot', 0xff3030, 3), rt)
    rest(0)

# ------------------------------------------------------------ slot machine: 3 reels spin & stop on 7-7-7, lever pull ('pull')
def slot_machine(rt):
    red = M_plastic('SlotRed', 0xc8102e); gold = M_brass()
    box('slot_lower', (.7, .5, .65), (0, 0, .325), red, rt, bev=.04, seg=3)
    box('slot_upper', (.7, .5, .16), (0, 0, 1.02), red, rt, bev=.03)
    for sx in (-1, 1): box(f'slot_side{sx}', (.08, .5, .35), (sx * .31, 0, .8), red, rt)
    box('slot_back', (.56, .05, .35), (0, .225, .8), M_black(), rt)
    box('reel_glass', (.56, .01, .3), (0, -.245, .8), M_glass(), rt)
    for z in (.65, .95): box(f'reel_frame{z}', (.58, .03, .02), (0, -.245, z), M_brass(), rt)
    box('slot_top', (.72, .52, .3), (0, 0, 1.25), gold, rt, bev=.05)
    text('jackpot', 'JACKPOT', .08, (0, -.265, 1.22), M_glow('JackpotTxt', 0xfff0a0, 4), rt)
    syms = ['7', '★', '♥', '$', '7', '♣', '★', '7']
    for r in range(3):
        rl = node(f'reel{r}', rt, (-.18 + r * .18, -.1, .8))
        cyl(f'drum{r}', .13, .15, (-.075, 0, 0), mat('ReelWhite', 0xfdfdf7, 0, .4), rl, 32, rot=(0, math.pi / 2, 0))
        for k, sy in enumerate(syms):
            a = k * 2 * math.pi / len(syms)
            t = text(f'sym{r}_{k}', sy, .09, (0, -math.cos(a) * .133, math.sin(a) * .133 - .03 * math.cos(a)), mat('SymRed' if sy == '7' else 'SymDark', 0xd01020 if sy == '7' else 0x202020, 0, .5), rl, depth=.004)
            t.rotation_euler = (math.pi / 2 + a, 0, 0)
        stop = 0.0
        clip(rl, 'pull', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (1.6 + r * .4, (-(6 + r * 2) * 2 * math.pi, 0, 0)), (3.5, (-(6 + r * 2) * 2 * math.pi, 0, 0))])
    box('tray', (.5, .15, .06), (0, -.3, .15), gold, rt)
    for k in range(8): cyl(f'coin{k}', .025, .005, (-.18 + k * .05, -.3, .19 + .006 * (k % 3)), gold, rt, 16)
    lv = node('lever', rt, (.37, 0, .7))
    cyl('lever_hub', .05, .06, (0, 0, 0), M_steel(), lv, 16, rot=(0, math.pi / 2, 0))
    cyl('lever_arm', .015, .45, (.07, 0, 0), M_steel(), lv, 10)
    sphere('lever_knob', .05, (.07, 0, .47), M_plastic('KnobRed', 0xe02020), lv, 16, 10)
    clip(lv, 'pull', 'rotation_euler', [(0, (0, 0, 0)), (.3, (-1.3, 0, 0)), (.6, (0, 0, 0)), (3.5, (0, 0, 0))])
    for k in range(10):
        b = node(f'bulb{k}', rt, (-.33 + k * .073, -.265, 1.38))
        sphere(f'bulb_glass{k}', .018, (0, 0, 0), M_glow('Bulb', 0xffe080, 5), b, 10, 6)
        clip(b, 'pull', 'scale', cyck(.5, [(1, 1, 1), (.6, .6, .6)] if k % 2 else [(.6, .6, .6), (1, 1, 1)]))
    rest(3.5)

# ------------------------------------------------------------ gacha capsule machine: knob turns, capsule drops ('dispense')
def gacha(rt):
    red = M_plastic('GachaRed', 0xe63946)
    box('gacha_base', (.42, .42, .55), (0, 0, .275), red, rt, bev=.03)
    lathe('dome', [(0, 1.05), (.2, 1.0), (.22, .78), (.2, .58), (0, .56)], (0, 0, 0), M_glass(), rt, 40, close_top=False, close_bot=False)
    lathe('cap', [(0, 1.12), (.12, 1.1), (.13, 1.04), (0, 1.04)], (0, 0, 0), red, rt, 32)
    box('neck', (.36, .36, .06), (0, 0, .58), red, rt)
    rnd = random.Random(6); cols = [0xffd34d, 0x8fd3ff, 0xb3f28a, 0xffb0d0, 0xc9a3ff, 0xff9f43]
    for k in range(34):
        r = rnd.uniform(0, .15); a = rnd.uniform(0, 6.28); z = .66 + rnd.uniform(0, .25)
        cg = node(f'capsule{k}', rt, (math.cos(a) * r, math.sin(a) * r, z), (rnd.uniform(0, 3), rnd.uniform(0, 3), 0))
        sphere(f'cap_top{k}', .035, (0, 0, 0), mat(f'Cap{k % 6}', cols[k % 6], 0, .3, alpha=.85), cg, 14, 8, (1, 1, 1))
    kn = node('knob', rt, (0, -.215, .38))
    cyl('knob_plate', .08, .015, (0, 0, 0), M_steel(), kn, 24, rot=(math.pi / 2, 0, 0))
    box('knob_handle', (.13, .03, .03), (0, -.025, 0), M_steel(), kn)
    clip(kn, 'dispense', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 2 * math.pi, 0)), (2.5, (0, 2 * math.pi, 0))])
    box('flap', (.12, .01, .1), (0, -.215, .14), M_black(), rt)
    out = node('prize_capsule', rt, (0, -.1, .2))
    sphere('pc_top', .04, (0, 0, .0), mat('CapGold', 0xffc000, .3, .3), out, 16, 8)
    clip(out, 'dispense', 'location', [(0, (0, -.1, .2)), (1.0, (0, -.1, .2)), (1.4, (0, -.25, .1)), (1.7, (0, -.32, .04)), (2.5, (0, -.36, .04))])
    clip(out, 'dispense', 'scale', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.05, (1, 1, 1)), (2.5, (1, 1, 1))])
    text('price', '₩1,000', .045, (0, -.215, .48), mat('PriceInk', 0xffffff, 0, .5), rt)
    rest(2.5)

# ------------------------------------------------------------ house of cards: 3-level tower, collapses ('collapse')
def house_of_cards(rt):
    face = mat('CardFace', 0xfbfaf6, 0, .5); back = mat('CardBack', 0x2244aa, 0, .5)
    W, H, T = .063, .088, .0006; lean = .32
    rnd = random.Random(3); cards = []
    levels = 3
    for lv in range(levels):
        n = levels - lv; z0 = lv * (H * math.cos(lean) + T * 2)
        x0 = -(n - 1) * W * .5
        for i in range(n):
            cx = x0 + i * W
            for side in (-1, 1):
                c = node(f'card_{lv}_{i}_{side}', rt, (cx + side * H * math.sin(lean) / 2 * 1.0, 0, z0 + H * math.cos(lean) / 2), (0, side * -lean, 0))
                box(f'card_face_{lv}_{i}_{side}', (H * .0 + .0006, W, H), (0, 0, 0), face, c).scale = (1, 1, 1)
                box(f'card_back_{lv}_{i}_{side}', (.0004, W * .92, H * .92), (side * .0006, 0, 0), back, c)
                cards.append(c)
            if i < n - 1 or True:
                if i < n - 1:
                    c = node(f'deck_{lv}_{i}', rt, (cx + W / 2, 0, z0 + H * math.cos(lean) + T), (0, math.pi / 2, 0))
                    box(f'deck_face_{lv}_{i}', (.0006, W, H), (0, 0, 0), face, c); cards.append(c)
    for k, c in enumerate(cards):
        p0 = tuple(c.location); r0 = tuple(c.rotation_euler)
        d = .1 + (p0[2] * 6) * .2 + rnd.uniform(0, .15)
        p1 = (p0[0] * 2.2 + rnd.uniform(-.06, .06), rnd.uniform(-.12, .12), .002 + k * .0007)
        r1 = (rnd.uniform(-.2, .2), math.pi / 2 * (1 if rnd.random() < .5 else -1), rnd.uniform(-1.5, 1.5))
        clip(c, 'collapse', 'location', [(0, p0), (1.0, p0), (1.0 + d, (p0[0] * 1.5, p1[1] * .5, p0[2] * .5)), (1.0 + d + .25, p1), (3.0, p1)])
        clip(c, 'collapse', 'rotation_euler', [(0, r0), (1.0, r0), (1.0 + d + .25, r1), (3.0, r1)])
    box('table', (.6, .4, .02), (0, 0, -.01), M_dark_wood(), rt)
    rest(0)
house_of_cards.keep_origin = True

# ------------------------------------------------------------ roulette wheel: wheel spins, ball orbits & drops ('spin')
def roulette(rt):
    wood = M_dark_wood(); gold = M_brass()
    lathe('bowl', [(0, 0), (.42, 0), (.45, .08), (.42, .12), (.36, .1), (0, .1)], (0, 0, 0), wood, rt, 64)
    wh = node('wheel', rt, (0, 0, .1))
    lathe('wheel_cone', [(0, .06), (.08, .05), (.3, .02), (.33, .0), (0, 0)], (0, 0, 0), wood, wh, 64)
    for k in range(37):
        a = k * 2 * math.pi / 37
        col = 0x0f8a3c if k == 0 else (0xc0101c if k % 2 else 0x141414)
        o = box(f'pocket{k}', (.045, .052, .004), (math.cos(a) * .3, math.sin(a) * .3, .012), mat(f'Pocket{0 if k == 0 else (1 if k % 2 else 2)}', col, 0, .4), wh)
        o.rotation_euler = (0, 0, a); o.scale = (1, 1, 1)
        box(f'fret{k}', (.06, .003, .015), (math.cos(a + .085) * .3, math.sin(a + .085) * .3, .018), gold, wh).rotation_euler = (0, 0, a + .085)
    cyl('turret', .03, .08, (0, 0, .06), gold, wh, 16)
    for k in range(4): box(f'turret_arm{k}', (.1, .008, .008), (math.cos(k * math.pi / 2) * .05, math.sin(k * math.pi / 2) * .05, .13), gold, wh).rotation_euler = (0, 0, k * math.pi / 2)
    clip(wh, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (4, (0, 0, 3 * 2 * math.pi))], linear=False)
    ball = node('ball_orbit', rt, (0, 0, .1))
    sphere('ball', .011, (.4, 0, .02), mat('Ivory', 0xfffff4, 0, .2), ball, 12, 8)
    clip(ball, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (4, (0, 0, -5 * 2 * math.pi))])
    clip(ball, 'spin', 'scale', [(0, (1, 1, 1)), (2.5, (1, 1, 1)), (3.3, (.75, .75, 1)), (4, (.75, .75, 1))])
    box('felt', (1.6, .9, .02), (.9, 0, -.01), mat('Felt', 0x116b3a, 0, .9), rt)
    for k in range(5): cyl(f'chip{k}', .02, .006, (.6 + .01 * (k % 2), -.2, k * .007), mat('Chip', [0xd01020, 0x2050d0][k % 2], 0, .4), rt, 20)
    rest(0)

# ------------------------------------------------------------ basketball hoop, ball arcs in ('shoot')
def basketball_hoop(rt):
    cyl('pole', .06, 3.0, (0, .9, 0), mat('PolePaint', 0x2a2a2a, .3, .4), rt, 16)
    box('arm', (.08, .9, .08), (0, .45, 3.0), mat('PolePaint', 0x2a2a2a, .3, .4), rt)
    box('backboard', (1.2, .04, .8), (0, 0, 3.05), mat('Board', 0xfafafa, 0, .2, alpha=.85), rt)
    box('board_square', (.45, .045, .32), (0, 0, 2.9), mat('BoardLine', 0xd03020, 0, .5), rt)
    box('board_square_in', (.41, .05, .28), (0, 0, 2.9), mat('Board', 0xfafafa, 0, .2, alpha=.85), rt)
    torus('rim', .23, .01, (0, -.27, 2.8), mat('Rim', 0xf05010, .4, .4), rt, 32, 8)
    net = node('net', rt, (0, -.27, 2.8))
    for k in range(12):
        a = k * math.pi / 6
        tube(f'net_cord{k}', [(math.cos(a) * .23, math.sin(a) * .23, 0), (math.cos(a + .26) * .19, math.sin(a + .26) * .19, -.2), (math.cos(a) * .15, math.sin(a) * .15, -.4)], .004, mat('Net', 0xffffff, 0, .8), net, 4)
    for r, z in ((.21, -.13), (.17, -.27)): torus(f'net_ring{z}', r, .003, (0, 0, z), mat('Net', 0xffffff, 0, .8), net, 24, 4)
    clip(net, 'shoot', 'scale', [(0, (1, 1, 1)), (1.15, (1, 1, 1)), (1.3, (1.1, 1.1, 1.25)), (1.6, (1, 1, 1)), (2.5, (1, 1, 1))])
    b = node('ball', rt)
    sphere('ball_body', .12, (0, 0, 0), mat('BallOrange', 0xe8661c, 0, .7), b, 24, 12)
    for k in range(2): torus(f'seam{k}', .121, .003, (0, 0, 0), mat('Seam', 0x111111, 0, .7), b, 32, 4, rot=(0 if k else math.pi / 2, 0, 0))
    pts = [(0, -3.0, 1.9), (0, -2.0, 3.6), (0, -.9, 3.6), (0, -.27, 2.95), (0, -.27, 2.4), (0, -.4, .12), (0, -.6, .5), (0, -.8, .12)]
    times = [0, .4, .8, 1.1, 1.3, 1.7, 1.95, 2.2]
    clip(b, 'shoot', 'location', [(t, p) for t, p in zip(times, pts)] + [(2.5, pts[-1])])
    clip(b, 'shoot', 'rotation_euler', [(0, (0, 0, 0)), (2.5, (-12, 0, 0))])
    b.location = pts[2]
    rest(0)
basketball_hoop.keep_origin = True

# ------------------------------------------------------------ Jenga tower: one block slides out, tower wobbles & falls ('pull', 'fall')
def jenga(rt):
    L, W, H = .075, .025, .015
    cols = [mat('JengaA', 0xe8c690, 0, .6), mat('JengaB', 0xdcb47a, 0, .6), mat('JengaC', 0xf0d4a4, 0, .6)]
    rnd = random.Random(8); blocks = []
    tower = node('tower', rt)
    for lv in range(16):
        for i in range(3):
            if (lv, i) in ((4, 1), (7, 0), (9, 2), (11, 1)): continue
            if lv % 2 == 0: loc, rot = (0, (i - 1) * W, lv * H + H / 2), (0, 0, 0)
            else: loc, rot = ((i - 1) * W, 0, lv * H + H / 2), (0, 0, math.pi / 2)
            bl = node(f'blk{lv}_{i}', tower, loc, rot)
            box(f'block{lv}_{i}', (L - .001, W - .001, H - .0008), (0, 0, 0), cols[(lv + i) % 3], bl, bev=.0015)
            blocks.append(bl)
    pulled = [b for b in blocks if b.name == 'blk6_1'][0]
    p0 = tuple(pulled.location)
    clip(pulled, 'pull', 'location', [(0, p0), (2.0, (p0[0] + .07, p0[1], p0[2])), (2.5, (p0[0] + .09, p0[1], p0[2] + .03))])
    clip(tower, 'pull', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, .012, 0)), (1.5, (0, -.01, 0)), (2.0, (0, .006, 0)), (2.5, (0, 0, 0))])
    for b in blocks:
        p = tuple(b.location); r = tuple(b.rotation_euler)
        hz = p[2] / (16 * H)
        tgt = (p[0] + .05 + hz * .25 + rnd.uniform(-.04, .04), p[1] + rnd.uniform(-.08, .08), H / 2 + rnd.uniform(0, .02))
        rt1 = (rnd.uniform(-.3, .3), rnd.uniform(0, 1.6), r[2] + rnd.uniform(-1, 1))
        d = .2 + (1 - hz) * .3
        clip(b, 'fall', 'location', [(0, p), (.2 + hz * .1, (p[0] + hz * .03, p[1], p[2])), (d + .6, tgt), (2.0, tgt)])
        clip(b, 'fall', 'rotation_euler', [(0, r), (.2, r), (d + .6, rt1), (2.0, rt1)])
    rest(0)

# ------------------------------------------------------------ treadmill: belt rollers spin, display blinks ('run')
def treadmill(rt):
    blk = M_black(); grey = mat('TreadGrey', 0x8a8f96, .5, .4)
    box('deck', (.8, 1.9, .12), (0, 0, .14), grey, rt, bev=.02)
    box('belt', (.6, 1.8, .01), (0, 0, .205), mat('Belt', 0x1c1c1c, 0, .9), rt)
    bl = node('belt_marks', rt)
    for k in range(12): box(f'belt_mark{k}', (.58, .02, .002), (0, -.9 + k * .15, .211), mat('BeltMark', 0x3a3a3a, 0, .9), bl)
    clip(bl, 'run', 'location', [(0, (0, 0, 0)), (.5, (0, -.15, 0))], linear=True)
    for y in (-.9, .9):
        r = node(f'roller{y}', rt, (0, y, .15))
        cyl(f'roller_cyl{y}', .06, .62, (-.31, 0, 0), M_steel(), r, 20, rot=(0, math.pi / 2, 0))
        clip(r, 'run', 'rotation_euler', [(0, (0, 0, 0)), (.5, (-2.5, 0, 0))], linear=True)
    for sx in (-1, 1):
        box(f'upright{sx}', (.06, .1, 1.2), (sx * .37, .85, .75), grey, rt, bev=.02).rotation_euler = (-.12, 0, 0)
        box(f'handrail{sx}', (.04, .6, .04), (sx * .37, .6, 1.12), blk, rt, bev=.015)
    box('console', (.8, .22, .3), (0, .95, 1.38), blk, rt, bev=.04).rotation_euler = (.5, 0, 0)
    dp = node('display', rt, (0, .86, 1.43), (.5, 0, 0))
    box('display_lcd', (.3, .01, .1), (0, 0, 0), M_glow('LCD', 0x40ff90, 2.5), dp)
    text('display_txt', '12.0 km/h', .035, (0, -.007, -.015), mat('LCDInk', 0x0a3018, 0, .5), dp)
    clip(dp, 'run', 'scale', cyck(1, [(1, 1, 1), (1, 1, 1), (1, 1, .97)]))
    rest(0)

# ------------------------------------------------------------ ping-pong table, ball bouncing across, paddles ('rally')
def ping_pong(rt):
    top = mat('PPBlue', 0x1f4fa0, 0, .35)
    box('table_top', (1.525, 2.74, .03), (0, 0, .745), top, rt)
    white = mat('PPLine', 0xffffff, 0, .4)
    for sx in (-1, 1): box(f'side_line{sx}', (.02, 2.74, .032), (sx * .752, 0, .745), white, rt)
    for sy in (-1, 1): box(f'end_line{sy}', (1.525, .02, .032), (0, sy * 1.36, .745), white, rt)
    box('center_line', (.003, 2.74, .032), (0, 0, .745), white, rt)
    box('net', (1.83, .005, .15), (0, 0, .84), mat('PPNet', 0x111111, 0, .8, alpha=.7), rt)
    box('net_top', (1.83, .012, .012), (0, 0, .915), white, rt)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'tleg{sx}{sy}', (.05, .05, .73), (sx * .65, sy * 1.2, .365), M_steel(), rt)
    b = node('pp_ball', rt)
    sphere('pp_ball_body', .02, (0, 0, 0), mat('PPBall', 0xff8a1a, 0, .4), b, 12, 8)
    xs = [(-.3, -1.6, .95), (.1, -.6, .78), (.25, 0, 1.0), (.35, .7, .78), (.3, 1.6, .95), (-.05, .6, .78), (-.2, 0, 1.0), (-.3, -.7, .78)]
    clip(b, 'rally', 'location', cyck(1.6, xs))
    for sy, x in ((-1, -.3), (1, .3)):
        p = node(f'paddle{sy}', rt, (x, sy * 1.7, .95), (0, 0, 0))
        cyl(f'blade{sy}', .08, .01, (0, 0, .07), mat('Rubber', 0xc01020 if sy < 0 else 0x111111, 0, .6), p, 24, rot=(math.pi / 2, 0, 0))
        box(f'paddle_handle{sy}', (.03, .02, .1), (0, 0, -.03), M_wood(), p)
        clip(p, 'rally', 'rotation_euler', cyck(1.6, [(.3 * sy, 0, 0), (-.2 * sy, 0, 0)] if sy < 0 else [(-.2 * sy, 0, 0), (.3 * sy, 0, 0)]))
    rest(0)

ASSETS = {'ka_baduk': baduk, 'ka_yut': yut, 'ka_claw_machine': claw_machine, 'ka_arcade_cabinet': arcade_cabinet, 'ka_slot_machine': slot_machine,
          'ka_gacha': gacha, 'ka_house_of_cards': house_of_cards, 'ka_roulette': roulette, 'ka_basketball_hoop': basketball_hoop,
          'ka_jenga': jenga, 'ka_treadmill': treadmill, 'ka_ping_pong': ping_pong}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
