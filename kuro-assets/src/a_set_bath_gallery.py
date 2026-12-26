"""Sets (HD upgrades of the old cutaway rooms ka_room_bathroom / ka_room_gallery):
ka_set_bathroom: luxury master bathroom (about 5 x 4 m): marble walls and floor, a freestanding tub with a floor-mounted
  filler, a glass rain-shower enclosure with a ceiling shower head and niche, a double vanity with two basins, faucets,
  a long backlit mirror, a wall-hung toilet, a heated towel rail with towels, a stool, toiletries, a plant and a window.
  Clips: 'illuminate', 'shower' (water streams fall), 'mirror' (mirror backlight fades up).
ka_set_gallery: white-cube art gallery (about 14 x 9 m): framed paintings (generated abstract and landscape canvases) on
  white walls with labels, a centre partition wall, two sculptures on plinths, a glass vitrine, benches, track spotlights
  and a reception desk with the gallery name.  Clips: 'illuminate', 'spot' (spotlights switch on one by one).
All names fictional (KURO).  run: python3 a_set_bath_gallery.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont, Image, ImageDraw, ImageFilter
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, window_wall, plant
from a_set_platform_board import sign, glow
from a_hero2 import sculpt, E, B, C

PI = math.pi
OFF = (.001, .001, .001)
def M_marble(): return mat('BG_Marble', 0xffffff, 0, .12, tex='marble_white_col.jpg', rtex='marble_white_rgh.jpg', coat=.8)
def M_porc(): return mat('BG_Porcelain', 0xf6f6f2, 0, .1, coat=1)
def M_gold(): return mat('BG_Brass', 0xc8a050, .95, .2)

def bathroom(rt):
    X0, X1, Y0, Y1, H = -2.5, 2.5, -2, 2, 2.8
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('BG_FloorMarble', 0xffffff, 0, .15, tex='marble_white_col.jpg', coat=.6), rt), 2.2)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('BG_Ceil', 0xf4f2ee, 0, .9), rt)
    mm = M_marble()
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), [(1.2, 2.4, 1.0, 2.3)]),
                         ('w_right', (X1, Y0), (X1, Y1), [(.3, 1.2, 0, 2.1)]), ('w_front', (X0, Y0), (X1, Y0), [])):
        o = wall(nm, a, b, rt, op, z1=H, m=mm, t=.12)
    for o in [o for o in rt.children_recursive if o.name.startswith('w_')]: uv_box(o, 2.6)
    box('win_glass', (.03, 1.2, 1.3), (X0, -2 + 1.8, 1.65), mat('BG_Frosted', 0xf0f4f4, 0, .3, transm=.7, alpha=.6), rt)
    plane_uv('outside', 4, 3, (X0 - 1.5, -.2, 1.6), mat('BG_Out', 0xffffff, 0, 1, emit=0xe8f0ff, emit_s=2.5), rt, rot=(0, 0, -PI / 2))
    # tub (freestanding, lathe) at left back
    tb = node('tub', rt, (-1.35, 1.1, 0), (0, 0, PI / 2))
    prof = [(0, .05), (.3, .05), (.36, .1), (.4, .45), (.42, .58), (.38, .58), (.35, .48), (.3, .16), (0, .14)]
    t = lathe('tub_shell', prof, (0, 0, 0), M_porc(), tb, 40); t.scale = (2.1, 1.0, 1.0)
    w_ = cyl('tub_water', .36, .01, (0, 0, .4), mat('BG_Water', 0xd8ecf0, 0, .02, transm=.95, alpha=.4, coat=1), tb, 40); w_.scale = (2.0, .92, 1)
    fl = node('tub_filler', rt, (-1.35 + 0, 1.1 - .95, 0))
    stick('filler_post', (0, 0, 0), (0, 0, .9), .018, M_gold(), fl, 12); stick('filler_spout', (0, 0, .9), (0, .28, .86), .015, M_gold(), fl, 12)
    rbox('bath_mat', (.9, .5, .015), (-.2, -.1, .008), mat('BG_Mat', 0xe8e4dc, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.8), rt, .01)
    # shower enclosure at right back
    sx, sy = 1.6, 1.25
    gm = mat('BG_ShowerGlass', 0xe8f2f4, 0, .02, transm=.95, alpha=.18)
    box('sh_glass_front', (1.7, .02, 2.1), (sx, sy - .75, 1.06), gm, rt)
    box('sh_glass_side', (.02, 1.4, 2.1), (sx - .85, sy, 1.06), gm, rt)
    box('sh_frame_top', (1.7, .03, .03), (sx, sy - .75, 2.12), M_blackmatte(), rt)
    box('sh_tray', (1.7, 1.5, .04), (sx, sy, .02), mat('BG_Slate', 0x3a3c3e, 0, .5), rt)
    cyl('sh_head', .15, .015, (sx, sy, 2.45), M_chrome(), rt, 32)
    stick('sh_arm', (sx, sy + .7, 2.5), (sx, sy, 2.47), .012, M_chrome(), rt, 10)
    box('sh_niche', (.5, .02, .3), (sx, Y1 - .07, 1.3), mat('BG_Niche', 0x2a2a2c, 0, .4), rt)
    for k in range(3): cyl(f'sh_bottle{k}', .03, .2, (sx - .15 + k * .14, Y1 - .12, 1.16), mat(f'BG_Bottle{k}', [0xf0e8dc, 0x2a2a2c, 0xc8d8c8][k], 0, .3), rt, 14)
    streams = node('shower_streams', rt, (sx, sy, 0))
    wmat = mat('BG_Stream', 0xe8f4ff, 0, .05, transm=.9, alpha=.35)
    r_ = random.Random(4)
    for k in range(40):
        a = r_.uniform(0, 2 * PI); rr = r_.uniform(0, .13)
        cyl(f'stream{k}', .0025, 2.4, (math.cos(a) * rr, math.sin(a) * rr, .04), wmat, streams, 4)
    streams.scale = OFF
    # double vanity on the front wall
    vn = node('vanity', rt, (.4, Y0 + .3, 0))
    rbox('van_cab', (2.2, .55, .5), (0, 0, .55), M_walnut(), vn, .01)
    box('van_top', (2.25, .58, .04), (0, 0, .82), M_marble(), vn)
    for s in (-1, 1):
        bs = lathe(f'basin{s}', [(0, 0), (.2, 0), (.22, .12), (.2, .12), (.18, .02), (0, .02)], (s * .55, 0, .84), M_porc(), vn, 32)
        bs.scale = (1.3, 1.0, 1.0)
        stick(f'faucet{s}', (s * .55, .22, .84), (s * .55, .22, 1.06), .012, M_gold(), vn, 10); stick(f'faucet_sp{s}', (s * .55, .22, 1.06), (s * .55, .1, 1.04), .01, M_gold(), vn, 10)
        cyl(f'soap{s}', .035, .16, (s * .9, .12, .84), mat('BG_Soap', 0x2a2a2c, 0, .3, coat=.6), vn, 16)
    mr = node('mirror', vn, (0, -.225, 1.55), (0, 0, PI))
    box('mirror_glass', (2.0, .02, .9), (0, 0, 0), mat('BG_Mirror', 0xffffff, 1.0, .02), mr)
    for nm_, sz, lc in (('t', (2.04, .03, .02), (0, -.005, .46)), ('b', (2.04, .03, .02), (0, -.005, -.46)), ('l', (.02, .03, .94), (-1.01, -.005, 0)), ('r', (.02, .03, .94), (1.01, -.005, 0))):
        box(f'mirror_frame_{nm_}', sz, lc, M_gold(), mr)
    bl = box('mirror_glow', (2.06, .01, .96), (0, .02, 0), glow('BG_MirrorGlow', 0xfff0d8, 4), mr)
    box('toothbrush_cup', (.07, .07, .1), (.95, Y0 + .45, .89), mat('BG_Cup', 0xe8e8e8, 0, .2), rt)
    # toilet (wall hung) on the right wall
    tl = node('toilet', rt, (X1 - .35, -.9, 0), (0, 0, PI / 2))
    sculpt('toilet_bowl', [E((0, 0, .38), .2, (1.0, 1.4, .65)), E((0, .1, .32), .17, (.9, 1.2, .6))], tl, M_porc())
    box('toilet_seat', (.38, .48, .03), (0, -.02, .45), M_porc(), tl)
    box('flush_plate', (.22, .02, .15), (0, .32, 1.0), M_chrome(), tl)
    # towel rail
    tr_ = node('towel_rail', rt, (X0 + .06, -1.0, 0), (0, 0, -PI / 2))
    for k in range(6): stick(f'tr_bar{k}', (-.25, 0, .6 + k * .14), (.25, 0, .6 + k * .14), .01, M_gold(), tr_, 8)
    for s in (-1, 1): stick(f'tr_side{s}', (s * .25, 0, .55), (s * .25, 0, 1.35), .014, M_gold(), tr_, 10)
    for k, c in enumerate((0xf4f0e8, 0x8a9a8a)):
        rbox(f'towel{k}', (.42, .05, .55), (0, -.04 - k * .03, 1.0 - k * .2), mat(f'BG_Towel{k}', c, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1.2), tr_, .02)
    cyl('stool', .18, .45, (-.4, -.9, 0), M_walnut(), rt, 24)
    plant('plant', rt, (X0 + .35, -1.65, 0), 1.3)
    lights = node('lights', rt)
    for k in range(3):
        for j in range(2): cyl(f'dl{k}{j}', .06, .01, (-1.6 + k * 1.6, -.9 + j * 1.8, H - .01), glow('BG_DL', 0xfff0dc, 10), lights, 16)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(streams, 'shower', 'scale', [(0, OFF), (.3, OFF), (.5, (1, 1, 1)), (3.5, (1, 1, 1)), (3.7, OFF), (4.0, OFF)])
    clip(bl, 'mirror', 'scale', [(0, OFF), (.5, OFF), (.51, (1, 1, 1)), (3.0, (1, 1, 1))])
    return rt

def painting_tex(k):
    def fn(im, d):
        W, H_ = im.size; r = random.Random(100 + k)
        style = k % 4
        if style == 0:                                  # colour-field
            cols = [tuple(r.randint(40, 230) for _ in range(3)) for _ in range(3)]
            d.rectangle([0, 0, W, H_], fill=cols[0]); d.rectangle([W * .1, H_ * .12, W * .9, H_ * .5], fill=cols[1]); d.rectangle([W * .1, H_ * .58, W * .9, H_ * .88], fill=cols[2])
        elif style == 1:                                # landscape
            for y in range(H_):
                t = y / H_; d.line([(0, y), (W, y)], fill=(int(120 + 100 * t), int(160 + 60 * t), int(220 - 40 * t)))
            for q in range(3):
                pts = [(0, H_)] + [(x, H_ * (.55 + .12 * q) - 60 * math.sin(x / W * 6 + q * 2) - r.randint(0, 30)) for x in range(0, W + 40, 40)] + [(W, H_)]
                d.polygon(pts, fill=(40 + q * 30, 70 + q * 25, 60 + q * 10))
        elif style == 2:                                # gestural strokes
            d.rectangle([0, 0, W, H_], fill=(236, 232, 222))
            for q in range(26):
                c = tuple(r.randint(0, 255) for _ in range(3)); x, y = r.randint(0, W), r.randint(0, H_)
                d.line([(x, y), (x + r.randint(-260, 260), y + r.randint(-160, 160))], fill=c, width=r.randint(6, 30))
        else:                                           # geometric
            d.rectangle([0, 0, W, H_], fill=(244, 240, 230))
            for q in range(9):
                c = r.choice([(220, 40, 40), (30, 60, 160), (240, 200, 30), (20, 20, 20)])
                x, y = r.randint(0, W - 100), r.randint(0, H_ - 100); s = r.randint(60, 260)
                (d.ellipse if q % 2 else d.rectangle)([x, y, x + s, y + s], fill=c)
            for q in range(5): d.line([(r.randint(0, W), 0), (r.randint(0, W), H_)], fill=(20, 20, 20), width=8)
    return fn

def gallery(rt):
    X0, X1, Y0, Y1, H = -7, 7, -4.5, 4.5, 4.0
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('BG_Concrete', 0xffffff, 0, .35, tex='concrete_col.jpg', coat=.5), rt), 3.0)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('BG_GCeil', 0xf2f2f0, 0, .9), rt)
    wm = mat('BG_White', 0xf6f6f4, 0, .8)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm, t=.2)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.2)
    wall('w_right', (X1, Y0), (X1, Y1), rt, [(1.0, 2.6, 0, 2.6)], z1=H, m=wm, t=.2)
    wall('w_front', (X0, Y0), (X1, Y0), rt, z1=H, m=wm, t=.2)
    box('partition', (4.0, .3, 3.0), (-1.0, .3, 1.5), wm, rt)
    # paintings: (wall, centre along wall, height, width, h)
    pm = mat('BG_FrameBlack', 0x141414, 0, .4)
    spots = []
    slots = [('+y', -5.0, 1.7, 1.6, 1.2), ('+y', -1.6, 1.8, 2.2, 1.5), ('+y', 2.2, 1.7, 1.2, 1.6), ('+y', 5.2, 1.75, 1.6, 1.1),
             ('-x', 2.5, 1.7, 1.4, 1.0), ('-x', -1.6, 1.7, 1.8, 1.3), ('p-', -2.2, 1.6, 1.2, .9), ('p-', .2, 1.6, 1.4, 1.0),
             ('p+', -1.0, 1.7, 2.4, 1.4), ('-y', -4.0, 1.7, 1.6, 1.2), ('-y', 0.5, 1.7, 1.3, 1.3)]
    for k, (wl, u, z, w, h) in enumerate(slots):
        tx = _tex(f'bg_paint{k}.jpg', (int(600 * w / h), 600), painting_tex(k))
        cm = mat(f'BG_Canvas{k}', 0xffffff, 0, .7, tex=tx)
        if wl == '+y': loc, rot, nrm = (u, Y1 - .12, z), (0, 0, 0), (0, -1, 0)
        elif wl == '-y': loc, rot, nrm = (u, Y0 + .12, z), (0, 0, PI), (0, 1, 0)
        elif wl == '-x': loc, rot, nrm = (X0 + .12, u, z), (0, 0, PI / 2), (1, 0, 0)
        elif wl == 'p-': loc, rot, nrm = (u, .3 - .17, z), (0, 0, 0), (0, -1, 0)
        else: loc, rot, nrm = (u, .3 + .17, z), (0, 0, PI), (0, 1, 0)
        fr = node(f'art{k}', rt, loc, rot)
        box(f'art{k}_frame', (w + .08, .04, h + .08), (0, .01, 0), pm, fr)
        plane_uv(f'art{k}_canvas', w, h, (0, -.012, 0), cm, fr)
        plane_uv(f'art{k}_label', .16, .08, (w / 2 + .25, -.002, -.35), mat('BG_Label', 0xffffff, 0, .6, tex=_tex(f'bg_label{k}.jpg', (240, 120), lambda im, d, k=k: (d.rectangle([0, 0, 240, 120], fill=(250, 250, 248)), d.text((12, 20), f'Untitled No.{k + 1}', font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20), fill=(30, 30, 30)), d.text((12, 60), 'oil on canvas, 2026', font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16), fill=(90, 90, 90))))), fr)
        spots.append((Vector(loc) + Vector(nrm) * 1.6 + Vector((0, 0, H - .3 - z)), Vector(loc)))
    # track lights
    trk = mat('BG_Track', 0x1a1a1c, .4, .4)
    for y in (-2.6, 2.6): box(f'track{y}', (12.5, .05, .04), (0, y, H - .04), trk, rt)
    sp_glows = []
    for k, (p, tgt) in enumerate(spots):
        g = node(f'spot{k}', rt, (p.x, max(-2.6, min(2.6, p.y)) if abs(p.y) < 3 else (2.6 if p.y > 0 else -2.6), H - .1))
        dvec = tgt - Vector(g.location); rotq = Vector((0, 0, -1)).rotation_difference(dvec.normalized())
        hd = node(f'spot{k}_head', g, (0, 0, -.12)); hd.rotation_euler = rotq.to_euler()
        stick(f'spot{k}_stem', (0, 0, .1), (0, 0, -.1), .01, trk, g, 8)
        cyl(f'spot{k}_can', .045, .16, (0, 0, -.08), trk, hd, 16)
        gl = cyl(f'spot{k}_lens', .038, .005, (0, 0, -.085), glow('BG_SpotLens', 0xfff4e0, 14), hd, 16); gl.scale = OFF; sp_glows.append(gl)
    # sculptures + plinths
    for k, (x, y) in enumerate(((3.0, -1.6), (-4.6, -2.0))):
        uv_box(box(f'plinth{k}', (.6, .6, 1.0), (x, y, .5), wm, rt), .5)
        if k == 0:
            sculpt(f'sculpt{k}', [C((x, y, 1.35), .08, .55, (0, .4, 0)), E((x + .1, y, 1.55), .14, (1, .6, 1.4), (0, -.5, .3)), B((x - .12, y, 1.15), .12)], rt, mat('BG_Bronze', 0x8a5a2a, .9, .35))
        else:
            tor = torus(f'sculpt{k}', .25, .07, (x, y, 1.35), mat('BG_Steel', 0xd8dade, 1.0, .12), rt) if 'torus' in globals() else None
            if tor: tor.rotation_euler = (PI / 2, 0, .5)
    vt = node('vitrine', rt, (4.6, 2.2, 0))
    box('vit_base', (1.2, .6, .9), (0, 0, .45), wm, vt); box('vit_glass', (1.18, .58, .45), (0, 0, 1.13), mat('BG_VitGlass', 0xe8f2f4, 0, .02, transm=.95, alpha=.18), vt)
    sculpt('vit_vase', [E((0, 0, 1.05), .12, (1, 1, 1.3)), C((0, 0, 1.25), .05, .1)], vt, mat('BG_Celadon', 0x9ab8a0, 0, .15, coat=1))
    for k, (x, y) in enumerate(((-1.0, -2.0), (-1.0, 2.4))):
        g = node(f'bench{k}', rt, (x, y, 0))
        rbox(f'bench{k}_top', (2.0, .5, .08), (0, 0, .45), mat('BG_Oak', 0xffffff, 0, .4, tex='wood_pine_col.jpg'), g, .01)
        for s in (-1, 1): box(f'bench{k}_leg{s}', (.06, .45, .42), (s * .85, 0, .21), M_blackmatte(), g)
    rc = node('reception', rt, (5.6, -3.4, 0))
    rbox('rc_desk', (1.8, .6, 1.05), (0, 0, .52), wm, rc, .01)
    sign('gallery_name', ['GALLERY KURO'], 2.2, .3, (X1 - .12, -3.4, 2.6), (246, 246, 244), (20, 20, 20), rt, rot=(0, 0, -PI / 2), res=(900, 120), emit=0)
    lights = node('lights', rt)
    for i in range(4):
        for j in range(2): box(f'panel{i}{j}', (1.4, .4, .03), (-5 + i * 3.3, -1.2 + j * 2.4, H - .02), glow('BG_GPanel', 0xf8f8f4, 3), lights)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, g in enumerate(sp_glows):
        t0 = .3 + k * .25
        clip(g, 'spot', 'scale', [(0, OFF), (t0, OFF), (t0 + .02, (1, 1, 1)), (4.0, (1, 1, 1))])
    return rt

from mathutils import Vector
for f in (bathroom, gallery): f.keep_origin = True
ASSETS = {'ka_set_bathroom': bathroom, 'ka_set_gallery': gallery}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
