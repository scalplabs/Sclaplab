"""Walk-in sets: a boxing gym with a ring, and a forensic morgue / autopsy room.
ka_set_boxing_gym: KURO 복싱 체육관 (about 12 x 9 m): a raised ring with corner posts, padded turnbuckles, three ropes
  and a canvas floor with the gym logo, heavy bags and a speed bag on chains, a timer clock, mirrors, a rack of gloves,
  a bench with skipping ropes, worn concrete floor and caged lamps.  Clips: 'illuminate', 'bag' (heavy bag swings),
  'bell' (round timer flips from 0:10 to 3:00 and lights up).
ka_set_morgue: KURO 국과수 autopsy room (about 8 x 6 m): a steel autopsy table under a surgical light, a body under a
  white sheet with a toe tag, a wall of refrigerated body drawers with handles (one pulled out), an instrument tray, a
  hanging scale, a sink station, an x-ray light box, tiled walls and cold fluorescent light.
  Clips: 'illuminate', 'drawer' (a drawer slides out), 'flicker'.
All names fictional (KURO).  run: python3 a_set_boxing_morgue.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign, glow, tile_tex

PI = math.pi
OFF = (.001, .001, .001)

def canvas_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(220, 214, 200))
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 180)
    d.ellipse([W / 2 - 320, H_ / 2 - 320, W / 2 + 320, H_ / 2 + 320], outline=(180, 30, 30), width=24)
    d.text((W / 2, H_ / 2), 'KURO', font=f, fill=(180, 30, 30), anchor='mm')
    d.text((W / 2, H_ / 2 + 200), 'BOXING', font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 70), fill=(30, 30, 30), anchor='mm')

def boxing_gym(rt):
    X0, X1, Y0, Y1, H = -6, 6, -4.5, 4.5, 4.0
    box('floor', (12, 9, .04), (0, 0, -.02), mat('BX_Floor', 0x6a6662, 0, .8, ntex='concrete_nrm.jpg' if os.path.exists(os.path.join(TEX, 'concrete_nrm.jpg')) else None, nstr=.8), rt)
    box('ceiling', (12, 9, .04), (0, 0, H + .02), mat('BX_Ceil', 0x2a2a2a, 0, .8), rt)
    brick = mat('BX_Brick', 0xffffff, 0, .85, tex='brick_red_col.jpg', ntex='brick_red_nrm.jpg', nstr=.8)
    for nm, a, b in (('w_back', (X0, Y1), (X1, Y1)), ('w_left', (X0, Y0), (X0, Y1)), ('w_right', (X1, Y0), (X1, Y1)), ('w_front', (X0, Y0), (X1, Y0))):
        wall(nm, a, b, rt, [(10.0, 11.2, 0, 2.3)] if nm == 'w_front' else [], z1=H, m=brick, t=.15)
    for o in list(rt.children):
        if o.type == 'MESH' and o.name.startswith('w_'): uv_box(o, 1.0)
    for k in range(6): stick(f'beam{k}', (X0, -4 + k * 1.6, H - .3), (X1, -4 + k * 1.6, H - .3), .1, mat('BX_Beam', 0x2a2a2e, .5, .5), rt, 4)
    # ring
    rg = node('ring', rt, (-1.5, .5, 0))
    S = 5.0
    box('ring_base', (S + .4, S + .4, .9), (0, 0, .45), mat('BX_Apron', 0x1a2a5a, 0, .6), rg)
    plane_uv('ring_canvas', S, S, (0, 0, .91), mat('BX_Canvas', 0xffffff, 0, .9, tex=_tex('bx_canvas.jpg', (1024, 1024), canvas_tex), ntex='fabric_gray_nrm.jpg', nstr=.5), rg, rot=(-PI / 2, 0, 0))
    corners = [(-S / 2, -S / 2, 0xd82a2a), (S / 2, -S / 2, 0x2a4ad8), (S / 2, S / 2, 0xf4f4f0), (-S / 2, S / 2, 0xf4f4f0)]
    for k, (x, y, c) in enumerate(corners):
        stick(f'post{k}', (x, y, .9), (x, y, 2.4), .06, M_satin(), rg, 10)
        rbox(f'pad{k}', (.25, .25, 1.0), (x, y, 1.75), mat(f'BX_Pad{c:06x}', c, 0, .5, coat=.2), rg, .06)
    for z in (1.3, 1.75, 2.2):
        for k in range(4):
            (x0, y0, _), (x1, y1, _) = corners[k], corners[(k + 1) % 4]
            stick(f'rope{z}{k}', (x0, y0, z), (x1, y1, z), .025, mat('BX_Rope', 0xd82a2a if z == 1.75 else 0xf4f4f0, 0, .5), rg, 8)
    for q in range(4): box(f'step{q}', (1.0, .4, .2), (S / 2 + .4, -S / 2 + .6, .1 + q * .2), mat('BX_Step', 0x3a3a3e, .3, .6), rg, rot=(0, 0, 0)) if q < 3 else None
    # heavy bags
    bags = []
    for k, x in enumerate((3.0, 4.4)):
        bg = node(f'heavybag{k}', rt, (x, 2.5, H - .3))
        stick(f'hb{k}_chain', (0, 0, 0), (0, 0, -.8), .01, M_satin(), bg, 4)
        cyl(f'hb{k}_body', .2, 1.2, (0, 0, -1.4), mat(f'BX_Bag{k}', (0x1a1a1a, 0x8a1a1a)[k], 0, .5, ntex='leather_black_nrm.jpg', nstr=.6), bg, 18)
        bags.append(bg)
    sb = node('speedbag', rt, (4.4, -1.0, 2.0))
    box('sb_platform', (.8, .8, .06), (0, 0, .3), M_walnut(), sb)
    sphere('sb_bag', .12, (0, 0, .05), mat('BX_SpeedBag', 0xd82a2a, 0, .4, coat=.3), sb, 14, 10, scale=(1, 1, 1.4))
    # timer clock
    tc = node('timer', rt, (X1 - .1, 1.5, 3.0), (0, 0, -PI / 2))
    rbox('timer_box', (1.0, .1, .45), (0, 0, 0), M_blackmatte(), tc, .02)
    t_a = node('timer_a', tc); t_b = node('timer_b', tc)
    sign('bx_timer_a', ['0:10'], .9, .36, (0, -.052, 0), (10, 10, 10), (255, 50, 40), t_a, res=(500, 200), emit=6)
    sign('bx_timer_b', ['3:00'], .9, .36, (0, -.053, 0), (10, 10, 10), (60, 255, 80), t_b, res=(500, 200), emit=6)
    t_b.scale = OFF
    box('mirror', (.02, 3.5, 2.0), (X0 + .09, -1.5, 1.3), mat('BX_Mirror', 0xffffff, 1, .03), rt)
    gr = node('glove_rack', rt, (-1.5, Y1 - .2, 0))
    box('gr_board', (2.4, .04, .6), (0, 0, 1.6), M_walnut(), gr)
    for q in range(8):
        stick(f'gr_peg{q}', (-1.0 + q * .28, 0, 1.6), (-1.0 + q * .28, -.15, 1.6), .01, M_satin(), gr, 4)
        c = (0xd82a2a, 0x1a1a1a, 0x2a4ad8, 0xf4f4f0)[q % 4]
        sphere(f'glove{q}', .1, (-1.0 + q * .28, -.18, 1.48), mat(f'BX_Glove{c:06x}', c, 0, .4, coat=.4), gr, 12, 10, scale=(1, .9, 1.3))
    bn = node('bench', rt, (-1.5, -3.6, 0))
    box('bn_top', (2.4, .4, .06), (0, 0, .45), mat('BX_Bench', 0xffffff, 0, .6, tex='wood_pine_col.jpg'), bn)
    for sx in (-1, 1): box(f'bn_leg{sx}', (.06, .38, .44), (sx * 1.1, 0, .22), M_satin(), bn)
    for q in range(3): torus(f'rope_coil{q}', .15, .01, (-.6 + q * .5, 0, .5), mat(f'BX_Skip{q}', (0xf0c020, 0x2a8ad0, 0xd82a2a)[q], 0, .5), bn, 16, 4)
    sign('bx_motto', ['땀은 배신하지 않는다'], 3.2, .5, (2.5, Y1 - .085, 3.0), (20, 20, 20), (240, 200, 60), rt, res=(1200, 187), emit=0)
    lights = node('lights', rt)
    for x in (-3.5, -1.5, .5, 3.5):
        for y in (-2, 1.5):
            stick(f'lamp_cord{x}{y}', (x, y, H), (x, y, 3.0), .006, M_blackmatte(), rt, 4)
            lathe(f'lamp_cage{x}{y}', [(0, .2), (.06, .2), (.28, 0), (.27, -.01), (.05, .19), (0, .19)], (x, y, 2.8), mat('BX_Shade', 0x2a2a2e, .5, .4, double=True), rt, 16)
            sphere(f'lamp_bulb{x}{y}', .07, (x, y, 2.82), glow('BX_Bulb', 0xfff0d0, 60), lights, 8, 6)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, bg in enumerate(bags): clip(bg, 'bag', 'rotation_euler', [(t, (.22 * math.exp(-t * .6) * math.sin(t * 4.2 + k), .05 * math.sin(t * 3), 0)) for t in [i * .125 for i in range(33)]])
    clip(t_a, 'bell', 'scale', [(0, (1, 1, 1)), (1.5, (1, 1, 1)), (1.55, OFF), (D_, OFF)])
    clip(t_b, 'bell', 'scale', [(0, OFF), (1.5, OFF), (1.55, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

def morgue(rt):
    X0, X1, Y0, Y1, H = -4, 4, -3, 3, 2.8
    box('floor', (8, 6, .04), (0, 0, -.02), mat('MG_Floor', 0x8a9a98, 0, .3, coat=.5), rt)
    box('drain', (.3, .3, .005), (0, 0, .003), mat('MG_Drain', 0x3a3a3a, .8, .4), rt)
    box('ceiling', (8, 6, .04), (0, 0, H + .02), mat('MG_Ceil', 0xe8ecec, 0, .8), rt)
    tm = mat('MG_Tile', 0xffffff, 0, .25, tex=_tex('mg_tile.jpg', (512, 512), tile_tex((214, 226, 224), (170, 180, 178), 8)), coat=.4)
    for nm, a, b in (('w_back', (X0, Y1), (X1, Y1)), ('w_left', (X0, Y0), (X0, Y1)), ('w_right', (X1, Y0), (X1, Y1)), ('w_front', (X0, Y0), (X1, Y0))):
        wall(nm, a, b, rt, [(3.4, 4.6, 0, 2.2)] if nm == 'w_front' else [], z1=H, m=tm, t=.12)
    for o in list(rt.children):
        if o.type == 'MESH' and o.name.startswith('w_'): uv_box(o, 1.0)
    steel = mat('MG_Steel', 0xd8dcdf, .9, .25)
    # autopsy table
    at = node('autopsy', rt, (0, 0, 0))
    box('at_top', (.85, 2.2, .06), (0, 0, .9), steel, at)
    for sx in (-1, 1): box(f'at_lip{sx}', (.03, 2.2, .06), (sx * .42, 0, .95), steel, at)
    stick('at_col', (0, 0, 0), (0, 0, .87), .12, steel, at, 12)
    box('at_base', (.6, .8, .05), (0, 0, .025), steel, at)
    sheet = mat('MG_Sheet', 0xf4f4f0, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1.2)
    sphere('body_torso', .25, (0, .2, 1.02), sheet, at, 16, 10, scale=(1.0, 2.4, .5))
    sphere('body_head', .13, (0, .9, 1.02), sheet, at, 14, 10, scale=(1, 1.1, .9))
    sphere('body_legs', .2, (0, -.6, 1.0), sheet, at, 14, 10, scale=(1.0, 2.2, .4))
    box('sheet_drape', (.8, 2.0, .01), (0, 0, 1.08), sheet, at)
    for sx in (-1, 1): sphere(f'foot{sx}', .05, (sx * .07, -1.08, 1.02), mat('MG_Skin', 0xd0b8a8, 0, .6), at, 10, 8, scale=(1, 1.6, 1))
    box('toe_tag', (.06, .01, .1), (.07, -1.14, .98), mat('MG_Tag', 0xf0e0a0, 0, .7), at)
    lp = node('surg_light', rt, (0, 0, H))
    stick('sl_drop', (0, 0, 0), (0, 0, -.6), .03, M_satin(), lp, 8)
    lathe('sl_head', [(0, .08), (.08, .08), (.35, -.05), (.34, -.06), (0, -.02)], (0, 0, -.65), mat('MG_LampHead', 0xe8ecec, .3, .3), lp, 24)
    # instrument tray + scale + sink
    tr = node('tray', rt, (.9, -.6, 0))
    box('tr_top', (.6, .4, .02), (0, 0, 1.0), steel, tr)
    stick('tr_col', (0, 0, 0), (0, 0, 1.0), .02, steel, tr, 8)
    for q in range(7): stick(f'tool{q}', (-.22 + q * .07, -.12, 1.02), (-.22 + q * .07, .12, 1.02), .005, M_chrome(), tr, 4)
    sc = node('scale', rt, (-1.0, 1.0, 0))
    stick('sc_chain', (0, 0, H), (0, 0, 1.9), .006, M_satin(), sc, 4)
    cyl('sc_dial', .15, .05, (0, 0, 1.8), mat('MG_Dial', 0xf4f4f0, 0, .4), sc, 20, rot=(PI / 2, 0, 0))
    lathe('sc_pan', [(0, 0), (.22, .05), (.2, .06), (0, .02)], (0, 0, 1.4), steel, sc, 20)
    sk = node('sink', rt, (-2.6, Y1 - .4, 0))
    box('sk_body', (1.6, .6, .9), (0, 0, .45), steel, sk)
    box('sk_basin', (1.4, .45, .02), (0, 0, .82), mat('MG_Basin', 0xa8acb0, .9, .3), sk)
    stick('sk_tap', (0, .25, .9), (0, .1, 1.25), .015, M_chrome(), sk, 8)
    # drawer wall on right
    dw = node('drawers', rt, (X1 - .5, 0, 0), (0, 0, -PI / 2))
    box('dw_frame', (4.4, .9, 2.2), (0, .2, 1.1), steel, dw)
    drawers = []
    for r in range(3):
        for c in range(4):
            x = -1.6 + c * 1.05; z = .45 + r * .7
            dg = node(f'dr{r}{c}', dw, (x, -.26, z))
            box(f'dr{r}{c}_door', (.95, .04, .6), (0, 0, 0), mat('MG_DrawerDoor', 0xe8ecef, .9, .22), dg)
            box(f'dr{r}{c}_handle', (.25, .06, .04), (0, -.04, .18), M_chrome(), dg)
            sign(f'mg_dr_no{r}{c}', [f'{r * 4 + c + 1:02d}'], .14, .07, (-.3, -.022, .2), (240, 240, 240), (30, 30, 30), dg, res=(200, 100), emit=0)
            if r == 0 and c == 1:
                box(f'dr{r}{c}_tray', (.7, 1.9, .04), (0, .95, -.2), steel, dg)
                sphere(f'dr{r}{c}_bodybag', .22, (0, .95, -.05), mat('MG_BodyBag', 0x1a1a1e, 0, .5), dg, 14, 10, scale=(1.2, 4, .5))
                drawers.append(dg)
    box('xray_box', (.02, 1.0, .7), (X0 + .08, -1.0, 1.6), glow('MG_Xray', 0xe8f4ff, 3), rt)
    sign('mg_name', ['KURO 과학수사연구소  부검실 2'], 2.4, .25, (0, Y1 - .07, 2.45), (230, 236, 236), (30, 60, 80), rt, res=(1100, 115), emit=0)
    lights = node('lights', rt)
    cyl('sl_glow', .3, .01, (0, 0, H - .72), glow('MG_SurgGlow', 0xf4fbff, 40), lights, 24)
    tubes = node('tubes', lights)
    for x in (-2.5, 2.5):
        for y in (-1.5, 1.5): box(f'tube{x}{y}', (1.2, .12, .02), (x, y, H - .03), glow('MG_Tube', 0xe0f4ff, 14), tubes)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    dg = drawers[0]; p = tuple(dg.location)
    dg.location = (p[0], p[1], p[2])
    clip(dg, 'drawer', 'location', [(0, p), (.4, p), (2.0, (p[0], p[1] - 1.9, p[2])), (D_, (p[0], p[1] - 1.9, p[2]))])
    dg.location = (p[0], p[1], p[2])
    clip(tubes, 'flicker', 'scale', [(t, (1, 1, 1) if random.Random(int(t * 12)).random() > .2 else OFF) for t in [i / 12 for i in range(49)]])
    return rt

for f in (boxing_gym, morgue): f.keep_origin = True
ASSETS = {'ka_set_boxing_gym': boxing_gym, 'ka_set_morgue': morgue}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
