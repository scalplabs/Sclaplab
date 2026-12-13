"""Batch 15: 3D app / SNS icons (glossy, beveled, ~0.5 m tall, facing -y) for explainer overlays.
run: python3 a_icons.py [name ...]
Every icon has a 'pop' clip (scale 0 -> overshoot -> 1, 0.6 s, play once) and a gentle 'float' loop. Some add their own clip.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector

TEAL, MAG = 0x15aba4, 0xdb078f
def G(name, c): return mat('Icon_' + name, c, 0, .25, coat=1.0)
WHITE = lambda: G('White', 0xfafafa)

def shape(name, pts, depth, m, parent, y=0.0, bev=.012):
    o = extrude_shape(name, pts, depth, m, parent, 'y', bev)
    o.location.y += y
    return o

def circle_pts(r, n=48, cx=0, cz=0, a0=0, a1=2 * math.pi):
    return [(cx + math.cos(a0 + (a1 - a0) * k / n) * r, cz + math.sin(a0 + (a1 - a0) * k / n) * r) for k in range(n)]

def rrect(w, h, r, n=8, cx=0, cz=0):
    pts = []
    for x, z, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n); pts.append((cx + x + math.cos(a) * r, cz + z + math.sin(a) * r))
    return pts

def anim(rt, extra=None):
    """pop + float on a pivot that holds every child"""
    piv = bpy.data.objects.new('icon', None); link(piv, rt)
    for o in list(rt.children):
        if o is not piv: o.parent = piv
    clip(piv, 'pop', 'scale', [(0, (0, 0, 0)), (.35, (1.15, 1.15, 1.15)), (.5, (.95, .95, .95)), (.6, (1, 1, 1))])
    clip(piv, 'float', 'location', [(0, (0, 0, 0)), (1.5, (0, 0, .04)), (3, (0, 0, 0))])
    clip(piv, 'float', 'rotation_euler', [(0, (0, 0, -.12)), (1.5, (0, 0, .12)), (3, (0, 0, -.12))])
    rest(.6)
    return piv

def disc(name, r, depth, m, parent, cz=0.0, y=0.0):
    o = cyl(name, r, depth, (0, y + depth / 2, cz), m, parent, 64, rot=(math.pi / 2, 0, 0), bev=.01)
    return o

# ------------------------------------------------------------ icons
def heart(rt):
    pts = []
    for k in range(64):
        t = 2 * math.pi * k / 64
        x = 16 * math.sin(t) ** 3; z = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((x * .016, z * .016 + .27))
    shape('heart', pts, .14, G('Red', 0xff3b5c), rt, bev=.03)
    anim(rt)

def like(rt):
    B = G('Blue', 0x2f7bf6)
    disc('badge', .26, .08, B, rt, .26)
    W = WHITE()
    box('fist', (.16, .06, .14), (.02, -.06, .21), W, rt, bev=.03)
    box('thumb', (.055, .06, .13), (-.04, -.06, .33), W, rt, bev=.025, rot=(0, -.25, 0))
    box('cuff', (.05, .06, .16), (-.1, -.06, .21), W, rt, bev=.015)
    anim(rt)

def chat(rt):
    pts = rrect(.56, .4, .12, cz=.3)
    tail = [(-.12, .1), (-.2, -.02), (-.02, .1)]
    shape('bubble', pts, .1, G('Teal', TEAL), rt)
    shape('tail', tail, .1, G('Teal', TEAL), rt)
    for k in range(3):
        d = sphere(f'dot{k}', .035, (-.11 + k * .11, -.01, .3), WHITE(), rt, 24, 12, (1, .5, 1))
        clip(d, 'typing', 'location', [(0, (d.location.x, -.01, .3)), (.2 + k * .15, (d.location.x, -.01, .34)), (.4 + k * .15, (d.location.x, -.01, .3)), (1.2, (d.location.x, -.01, .3))])
    anim(rt)

def bell(rt):
    Y = G('Gold', 0xf6b81c)
    sw = bpy.data.objects.new('bell_swing', None); link(sw, rt); sw.location = (0, 0, .5)
    lathe('bell', [(0, 0), (.04, 0), (.05, -.03), (.12, -.1), (.15, -.25), (.19, -.36), (.2, -.39), (.0, -.39)], (0, 0, 0), Y, sw, 48)
    torus('top_ring', .03, .012, (0, 0, .015), Y, sw, 24, 8, rot=(math.pi / 2, 0, 0))
    sphere('clapper', .045, (0, 0, -.41), Y, sw, 24, 12)
    clip(sw, 'ring', 'rotation_euler', [(0, (0, 0, 0)), (.1, (0, .35, 0)), (.25, (0, -.3, 0)), (.4, (0, .22, 0)), (.55, (0, -.14, 0)), (.7, (0, .06, 0)), (.85, (0, 0, 0)), (2, (0, 0, 0))])
    disc('badge', .07, .05, G('Red', 0xff3b5c), rt, .42, -.17).location.x = .14
    anim(rt)

def play_button(rt):
    shape('frame', rrect(.62, .44, .12, cz=.25), .12, G('Red', 0xff2a2a), rt)
    shape('triangle', [(-.07, .17), (-.07, .33), (.1, .25)], .02, WHITE(), rt, y=-.068, bev=.008)
    anim(rt)

def location_pin(rt):
    R = G('Red', 0xff3b5c)
    pts = [(0, 0)] + [(math.cos(a) * .17, .37 + math.sin(a) * .17) for a in [(-.35 + (math.pi + .7) * k / 40) for k in range(41)]]
    pts = [(0, 0)] + [(math.cos(a) * .17, .37 + math.sin(a) * .17) for a in [(-math.pi / 2 + .9 + (2 * math.pi - 1.8) * k / 48) for k in range(49)]]
    shape('pin', pts, .14, R, rt, bev=.03)
    disc('hole', .065, .02, WHITE(), rt, .37, -.081)
    cyl('shadow', .1, .002, (0, 0, -.004), mat('IconShadow', 0x000000, 0, 1, alpha=.25), rt, 32).scale = (1, .5, 1)
    anim(rt)

def wifi(rt):
    B = G('Teal', TEAL)
    for k, r in enumerate((.12, .22, .32)):
        pts = circle_pts(r + .035, 24, 0, .05, math.pi / 4, 3 * math.pi / 4) + list(reversed(circle_pts(r - .035, 24, 0, .05, math.pi / 4, 3 * math.pi / 4)))
        o = shape(f'arc{k}', pts, .08, B, rt, bev=.012)
        clip(o, 'signal', 'scale', [(0, (1, 1, 1)), (.3 * k + .1, (0, 0, 0)), (.3 * k + .4, (1, 1, 1)), (1.6, (1, 1, 1))])
    sphere('dot', .045, (0, .04, .06), B, rt, 24, 12)
    anim(rt)

def battery(rt):
    shape('shell', rrect(.5, .26, .05, cz=.2), .12, G('Dark', 0x2b2d33), rt)
    shape('nub', rrect(.04, .1, .015, cx=.27, cz=.2), .08, G('Dark', 0x2b2d33), rt)
    box('slot', (.44, .02, .2), (0, -.06, .2), G('Black', 0x0d0e10), rt)
    lv = bpy.data.objects.new('level', None); link(lv, rt); lv.location = (-.2, -.075, .2)
    box('level_bar', (.4, .02, .17), (.2, 0, 0), mat('Icon_Green', 0x2fd36a, 0, .3, emit=0x2fd36a, emit_s=1.5), lv, bev=.01)
    clip(lv, 'charge', 'scale', [(0, (.05, 1, 1)), (2.5, (1, 1, 1)), (3, (1, 1, 1))])
    anim(rt)

def check(rt):
    disc('badge', .26, .1, G('Green', 0x22c55e), rt, .26)
    shape('tick', [(-.13, .27), (-.09, .31), (-.03, .24), (.12, .4), (.16, .36), (-.03, .17)], .02, WHITE(), rt, y=-.058, bev=.006)
    anim(rt)

def cross(rt):
    disc('badge', .26, .1, G('Red', 0xff3b5c), rt, .26)
    for a in (math.pi / 4, -math.pi / 4):
        b = box(f'bar{a}', (.3, .03, .065), (0, -.058, .26), WHITE(), rt, bev=.02, rot=(0, a, 0))
    anim(rt)

def question(rt):
    disc('badge', .26, .1, G('Purple', 0x7c5cff), rt, .26)
    text('q', '?', .36, (0, -.058, .14), WHITE(), rt, depth=.02)
    anim(rt)

def exclaim(rt):
    disc('badge', .26, .1, G('Amber', 0xf59e0b), rt, .26)
    text('ex', '!', .36, (0, -.058, .14), WHITE(), rt, depth=.02)
    anim(rt)

def star(rt):
    pts = [((.28 if k % 2 == 0 else .12) * math.sin(k * math.pi / 5), .27 + (.28 if k % 2 == 0 else .12) * math.cos(k * math.pi / 5)) for k in range(10)]
    shape('star', pts, .12, G('Gold', 0xf6b81c), rt, bev=.025)
    anim(rt)

def gear(rt):
    pts = []
    n = 10
    for k in range(n * 4):
        a = 2 * math.pi * k / (n * 4); r = .26 if (k % 4) in (1, 2) else .2
        pts.append((math.cos(a) * r, .27 + math.sin(a) * r))
    sp = bpy.data.objects.new('gear_spin', None); link(sp, rt); sp.location = (0, 0, .27)
    o = shape('gear', [(x, z - .27) for x, z in pts], .1, G('Gray', 0x8b93a1), sp, bev=.01)
    hole = cyl('hole_cut', .08, .4, (0, .2, 0), None, None, 32, rot=(math.pi / 2, 0, 0))
    boolean(o, [hole])
    clip(sp, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (4, (0, 2 * math.pi, 0))], linear=True)
    anim(rt)

def magnifier(rt):
    D = G('Dark', 0x2b2d33)
    torus('ring', .14, .03, (-.04, 0, .32), D, rt, 48, 16, rot=(math.pi / 2, 0, 0))
    cyl('lens', .125, .01, (-.04, .005, .32), mat('IconLens', 0xbfe6ff, 0, .05, transm=.6, ior=1.4), rt, 48, rot=(math.pi / 2, 0, 0))
    h = cyl('handle', .035, .2, (.07, 0, .21), D, rt, 24, rot=(0, math.radians(135), 0), bev=.008)
    anim(rt)

def hashtag(rt):
    M_ = G('Teal', TEAL)
    for k, x in enumerate((-.07, .07)): box(f'v{k}', (.05, .1, .48), (x, 0, .26), M_, rt, bev=.015, rot=(0, .2, 0))
    for k, z in enumerate((.19, .33)): box(f'h{k}', (.42, .1, .05), (0, 0, z), M_, rt, bev=.015)
    anim(rt)

def mail(rt):
    shape('env', rrect(.56, .38, .05, cz=.25), .1, WHITE(), rt)
    R = G('Red', 0xff3b5c)
    for s in (-1, 1): tube(f'v{s}', [Vector((s * .25, -.055, .41)), Vector((0, -.055, .24))], .015, R, rt, 8)
    disc('badge', .07, .05, R, rt, .44, -.06).location.x = .27
    anim(rt)

def camera(rt):
    shape('body', rrect(.56, .38, .08, cz=.24), .18, G('Dark', 0x2b2d33), rt)
    shape('hump', rrect(.18, .1, .03, cx=-.1, cz=.44), .14, G('Dark', 0x2b2d33), rt, y=.02)
    disc('lens_ring', .13, .06, G('Gray', 0x8b93a1), rt, .24, -.1)
    disc('lens', .09, .04, mat('IconGlassLens', 0x10141c, .3, .05, coat=1), rt, .24, -.125)
    sphere('flash', .02, (.2, -.01, .37), mat('IconFlash', 0xfff6d0, 0, .3, emit=0xfff6d0, emit_s=2), rt, 16, 8)
    anim(rt)

def notification(rt):
    disc('badge', .2, .08, G('Red', 0xff3b5c), rt, .22)
    text('num', '3', .24, (0, -.05, .135), WHITE(), rt, depth=.02)
    anim(rt)

def thumbs_down(rt):
    like(rt)
    for o in rt.children: o.rotation_euler = (0, math.pi, 0); o.location.z = .52
    rest(.6)

def coin_won(rt):
    Y = mat('Icon_GoldCoin', 0xf6b81c, 1, .25)
    disc('coin', .24, .06, Y, rt, .25)
    torus('rim_f', .22, .012, (0, -.032, .25), Y, rt, 48, 8, rot=(math.pi / 2, 0, 0))
    text('won', '₩', .26, (0, -.035, .155), mat('Icon_GoldDark', 0xc8901a, 1, .3), rt, depth=.012)
    anim(rt)

ASSETS = {'ka_icon_heart': heart, 'ka_icon_like': like, 'ka_icon_chat': chat, 'ka_icon_bell': bell, 'ka_icon_play': play_button,
          'ka_icon_pin': location_pin, 'ka_icon_wifi': wifi, 'ka_icon_battery': battery, 'ka_icon_check': check, 'ka_icon_x': cross,
          'ka_icon_question': question, 'ka_icon_exclaim': exclaim, 'ka_icon_star': star, 'ka_icon_gear': gear, 'ka_icon_search': magnifier,
          'ka_icon_hashtag': hashtag, 'ka_icon_mail': mail, 'ka_icon_camera': camera, 'ka_icon_badge': notification, 'ka_icon_coin_won': coin_won}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
