"""Walk-in sets: a love-motel style room and a billiards hall (당구장).
ka_set_motel_room: KURO 모텔 room (about 5 x 6 m): a double bed with a quilted headboard, crumpled sheets and pillows,
  bedside tables with lamps and a phone, a big wall TV with a PC desk and gaming chair, a sofa, a mini fridge with
  drinks, a mirror wall, mood lighting (purple LED cove and a red ceiling strip), heavy blackout curtains, a bathroom
  glass partition, slippers and a key card holder by the door.  Clips: 'illuminate', 'mood' (LED colour shifts), 'door'.
ka_set_billiards: KURO 당구장 (about 10 x 8 m): four carom/pool tables with green cloth, balls, cues and chalk, pendant
  table lamps, a wall cue rack, scoreboards, a counter with a vending machine and cup noodles, plastic chairs, ashtray
  stands, a TV and a hall sign.  Clips: 'illuminate', 'break' (cue strikes and balls scatter).
All names fictional (KURO).  run: python3 a_set_motel_billiards.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, exec_chair

PI = math.pi
OFF = (.001, .001, .001)

def motel_room(rt):
    X0, X1, Y0, Y1, H = -2.5, 2.5, -3, 3, 2.6
    box('floor', (5, 6, .04), (0, 0, -.02), mat('MT_Floor', 0xffffff, 0, .4, tex='wood_walnut_col.jpg' if os.path.exists(os.path.join(TEX, 'wood_walnut_col.jpg')) else 'wood_oak_col.jpg', coat=.3), rt)
    box('ceiling', (5, 6, .04), (0, 0, H + .02), mat('MT_Ceil', 0x1a1620, 0, .8), rt)
    wm = mat('MT_Wall', 0x3a2e3a, 0, .7, ntex='fabric_gray_nrm.jpg', nstr=.4)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [(.3, 1.2, 0, 2.1)], z1=H, m=wm, t=.12)
    # bed against back wall
    bd = node('bed', rt, (-.3, 1.8, 0))
    rbox('bed_base', (1.7, 2.1, .35), (0, 0, .2), mat('MT_BedBase', 0x2a1e24, 0, .5), bd, .03)
    rbox('bed_mat', (1.6, 2.0, .25), (0, 0, .5), mat('MT_Sheet', 0xf4f2f4, 0, .9), bd, .06)
    for q in range(8):
        r_ = random.Random(q); sphere(f'sheet_lump{q}', .3, (r_.uniform(-.5, .5), r_.uniform(-.8, .2), .62), mat('MT_Sheet', 0xf4f2f4, 0, .9), bd, 10, 6, scale=(1.4, 1.1, .3))
    rbox('duvet', (1.62, 1.1, .1), (0, -.4, .67), mat('MT_Duvet', 0xe8d8e8, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1), bd, .05, rot=(0, .03, .05))
    for s in (-1, 1): rbox(f'pillow{s}', (.6, .4, .16), (s * .38, .78, .72), mat('MT_Pillow', 0xf8f6f8, 0, .9), bd, .07, rot=(.2, 0, s * .1))
    hb = node('headboard', bd, (0, 1.08, 0))
    for r in range(3):
        for c in range(6): rbox(f'hb_tuft{r}{c}', (.36, .08, .3), (-1.0 + c * .4, 0, .75 + r * .32), mat('MT_Velvet', 0x5a1a3a, 0, .6, coat=.2), hb, .1)
    for s in (-1, 1):
        nt = node(f'night{s}', rt, (-.3 + s * 1.25, 2.6, 0))
        box(f'nt{s}_body', (.5, .4, .5), (0, 0, .25), mat('MT_Night', 0x1a1418, 0, .3, coat=.6), nt)
        lathe(f'nt{s}_lamp', [(0, 0), (.06, 0), (.04, .3), (.13, .32), (.16, .5), (0, .5)], (0, 0, .5), mat('MT_LampShade', 0xf0d8b0, 0, .6, transm=.4), nt, 18)
    rbox('phone', (.16, .2, .07), (-1.55, 2.55, .54), mat('MT_Phone', 0xf4f0e8, 0, .4), rt, .02)
    # TV + PC desk on right wall
    tv = node('tv', rt, (X1 - .08, .5, 1.5), (0, 0, PI / 2))
    rbox('tv_body', (1.5, .05, .85), (0, 0, 0), M_blackgloss(), tv, .01)
    box('tv_screen', (1.44, .005, .79), (0, .028, 0), mat('MT_TVScreen', 0x2a3a6a, 0, .1, emit=0x3a5aa8, emit_s=1.2), tv)
    box('pc_desk', (.6, 1.6, .04), (X1 - .35, .5, .75), mat('MT_Desk', 0x1a1418, 0, .3, coat=.6), rt)
    rbox('pc_tower', (.2, .45, .45), (X1 - .3, -.15, .23), M_blackgloss(), rt, .02)
    box('pc_rgb', (.005, .3, .3), (X1 - .405, -.15, .25), glow('MT_RGB', 0xff2aa0, 4), rt)
    exec_chair('gaming_chair', rt, (X1 - 1.1, .5, 0), PI / 2, 0x1a1a1a, True)
    # sofa + fridge
    sf = node('sofa', rt, (-1.9, -.9, 0), (0, 0, PI / 2))
    lm_ = mat('MT_Sofa', 0x6a1a3a, 0, .5, coat=.3)
    rbox('sf_seat', (1.6, .7, .4), (0, 0, .25), lm_, sf, .06); rbox('sf_back', (1.6, .2, .45), (0, .3, .62), lm_, sf, .06)
    rbox('fridge', (.5, .5, .6), (1.8, -2.4, .3), mat('MT_Fridge', 0x1a1a1a, .2, .3), rt, .03)
    for q in range(4): lathe(f'drink{q}', [(0, 0), (.03, 0), (.03, .12), (.0, .12)], (1.65 + q * .1, -2.4, .6), mat(f'MT_Drink{q}', (0x2a8ad0, 0xe82a2a, 0xf0c020, 0x2ad06a)[q], .5, .3), rt, 10)
    box('mirror_wall', (.02, 2.2, 1.6), (X0 + .07, 1.8, 1.4), mat('MT_Mirror', 0xffffff, 1, .03), rt)
    # bathroom glass partition (front-left)
    box('bath_glass', (2.0, .03, 2.4), (-1.4, -1.8, 1.2), mat('MT_BathGlass', 0xc8d8e0, 0, .1, transm=.6, alpha=.45), rt)
    box('bath_tile', (2.3, 1.1, .02), (-1.35, -2.4, .01), mat('MT_BathTile', 0xd8d8dc, 0, .2, coat=.6), rt)
    lathe('bath_basin', [(0, 0), (.22, 0), (.25, .15), (.22, .15), (.2, .02), (0, .02)], (-2.1, -2.55, .8), mat('MT_Basin', 0xf8f8f8, 0, .1, coat=.8), rt, 20)
    # curtains on back-right
    for q in range(8): box(f'curtain{q}', (.25, .06, 2.4), (.9 + q * .2, Y1 - .15, 1.25), mat('MT_Curtain', 0x2a1a2a, 0, .9), rt, rot=(0, 0, .25 if q % 2 else -.25))
    # door, slippers, key holder
    dr = node('door', rt, (.3, Y0, 0))
    box('door_slab', (.9, .05, 2.1), (.45, 0, 1.05), mat('MT_Door', 0x2a1e18, 0, .5), dr)
    stick('door_handle', (.8, .05, 1.0), (.8, .1, 1.0), .015, M_satin(), dr, 8)
    rbox('key_holder', (.12, .04, .18), (1.4, Y0 + .08, 1.2), M_blackgloss(), rt, .01)
    box('key_slot_led', (.04, .005, .01), (1.4, Y0 + .1, 1.27), glow('MT_KeyLED', 0x2aff6a, 20), rt)
    for s in (-1, 1): rbox(f'slipper{s}', (.12, .28, .04), (.65 + s * .1, Y0 + .4, .02), mat('MT_Slipper', 0xf4f4f0, 0, .9), rt, .03)
    sign('mt_room_no', ['302'], .25, .1, (.75, Y0 - .03, 2.25), (180, 150, 80), (20, 20, 20), rt, res=(250, 100), emit=0)
    # mood lighting
    mood_a = node('mood_purple', rt); mood_b = node('mood_red', rt)
    for y in (-2.8, 2.8): box(f'cove_p{y}', (4.8, .04, .03), (0, y, H - .08), glow('MT_Purple', 0xa040ff, 12), mood_a)
    for x in (-2.3, 2.3): box(f'cove_px{x}', (.04, 5.6, .03), (x, 0, H - .08), glow('MT_Purple', 0xa040ff, 12), mood_a)
    box('red_strip', (2.2, .05, .02), (-.3, 1.8, H - .03), glow('MT_Red', 0xff2a4a, 20), mood_b)
    mood_b.scale = OFF
    lights = node('lights', rt)
    for s in (-1, 1): sphere(f'lamp_bulb{s}', .05, (-.3 + s * 1.25, 2.6, .9), glow('MT_LampBulb', 0xffc890, 30), lights, 8, 6)
    for x, y in ((-1.2, -.5), (1.0, -.5), (.6, 1.5)): cyl(f'down{x}{y}', .05, .01, (x, y, H - .005), glow('MT_Down', 0xffd8b0, 60), lights, 12)
    lights.scale = OFF
    D_ = 4.0
    for o in (lights, mood_a): clip(o, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(mood_a, 'mood', 'scale', [(0, (1, 1, 1)), (1.0, (1, 1, 1)), (1.05, OFF), (2.5, OFF), (2.55, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(mood_b, 'mood', 'scale', [(0, OFF), (1.0, OFF), (1.05, (1, 1, 1)), (2.5, (1, 1, 1)), (2.55, OFF), (D_, OFF)])
    clip(dr, 'door', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.2, (0, 0, 1.4)), (2.6, (0, 0, 1.4)), (D_, (0, 0, 0))])
    return rt

BALLS = (0xf8f8f4, 0xf0c020, 0xd82a2a)
POOL = (0xf0c020, 0x2a4ad8, 0xd82a2a, 0x6a2a9a, 0xf07a20, 0x2a8a4a, 0x8a2a2a, 0x1a1a1a, 0xf0c020, 0x2a4ad8, 0xd82a2a, 0x6a2a9a, 0xf07a20, 0x2a8a4a, 0x8a2a2a)

def table(name, parent, loc, pool, balls_out):
    g = node(name, parent, loc)
    wood = mat('BL_Wood', 0x5a2e1a, 0, .35, coat=.5)
    rbox(f'{name}_body', (2.7, 1.5, .55), (0, 0, .52), wood, g, .04)
    for sx in (-1, 1):
        for sy in (-1, 1): rbox(f'{name}_leg{sx}{sy}', (.16, .16, .3), (sx * 1.15, sy * .6, .15), wood, g, .03)
    box(f'{name}_cloth', (2.5, 1.3, .02), (0, 0, .8), mat('BL_Cloth' + ('P' if pool else 'C'), 0x1a6a3a if not pool else 0x1a4a8a, 0, .95, ntex='fabric_green_nrm.jpg', nstr=1.2), g)
    for sy in (-1, 1): box(f'{name}_cush{sy}', (2.5, .08, .06), (0, sy * .69, .82), mat('BL_Cush', 0x1a5a32 if not pool else 0x163a6a, 0, .9), g)
    for sx in (-1, 1): box(f'{name}_cushx{sx}', (.08, 1.42, .06), (sx * 1.29, 0, .82), mat('BL_Cush', 0x1a5a32 if not pool else 0x163a6a, 0, .9), g)
    for sx in (-1, 0, 1):
        for sy in (-1, 1):
            if pool: cyl(f'{name}_pocket{sx}{sy}', .06, .03, (sx * 1.25, sy * .65, .815), M_blackmatte(), g, 12)
    for q in range(6): sphere(f'{name}_dot{q}', .008, (-1.0 + q * .4, .7, .855), mat('BL_Dot', 0xf4f0e0, 0, .4), g, 6, 4)
    bl = node(f'{name}_balls', g, (0, 0, .842))
    if pool:
        k = 0
        for r in range(5):
            for c in range(r + 1):
                sphere(f'{name}_b{k}', .028, (.5 + r * .049, (c - r / 2) * .057, 0), mat(f'BL_Ball{POOL[k]:06x}', POOL[k], 0, .1, coat=1), bl, 14, 10); k += 1
        sphere(f'{name}_cue_ball', .028, (-.6, 0, 0), mat('BL_Ball_white', 0xf8f8f4, 0, .1, coat=1), bl, 14, 10)
    else:
        for q, c in enumerate(BALLS): sphere(f'{name}_b{q}', .0305, (-.5 + q * .5, (q - 1) * .2, 0), mat(f'BL_Ball{c:06x}', c, 0, .1, coat=1), bl, 14, 10)
    balls_out.append(bl)
    stick(f'{name}_cue', (-1.0, .4, .86), (.3, .85, 1.05), .012, mat('BL_Cue', 0xd8b080, 0, .4, coat=.4), g, 8)
    box(f'{name}_chalk', (.025, .025, .025), (1.29, .68, .865), mat('BL_Chalk', 0x2a6ad8, 0, .8), g)
    lt = node(f'{name}_lamp', g, (0, 0, 2.0))
    box(f'{name}_lamp_bar', (1.6, .12, .06), (0, 0, .05), M_blackmatte(), lt)
    for q in range(3):
        lathe(f'{name}_shade{q}', [(0, .12), (.04, .12), (.2, 0), (.19, -.01), (.035, .11), (0, .11)], (-.55 + q * .55, 0, -.1), mat('BL_Shade', 0x1a5a32, .2, .4, double=True), lt, 18)
    return g

def billiards(rt):
    X0, X1, Y0, Y1, H = -5, 5, -4, 4, 2.9
    box('floor', (10, 8, .04), (0, 0, -.02), mat('BL_Floor', 0xffffff, 0, .5, tex='carpet_gray_col.jpg', ntex='carpet_gray_nrm.jpg', nstr=1), rt)
    box('ceiling', (10, 8, .04), (0, 0, H + .02), mat('BL_Ceil', 0x2a2620, 0, .8), rt)
    wm = mat('BL_Wall', 0x8a7a5a, 0, .7)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [(8.4, 9.4, 0, 2.2)], z1=H, m=wm, t=.12)
    balls = []
    lamp_glows = node('lights', rt)
    for k, (x, y, pool) in enumerate(((-2.3, 1.8, False), (2.3, 1.8, False), (-2.3, -1.2, True), (2.3, -1.2, False))):
        table(f'tbl{k}', rt, (x, y, 0), pool, balls)
        for q in range(3): sphere(f'tbl{k}_bulb{q}', .05, (x - .55 + q * .55, y, 1.92), glow('BL_Bulb', 0xfff0d8, 40), lamp_glows, 8, 6)
    lamp_glows.scale = OFF
    # cue rack + scoreboards
    cr = node('cue_rack', rt, (0, Y1 - .1, 0))
    box('cr_board', (1.8, .04, 1.4), (0, 0, 1.2), M_walnut(), cr)
    for q in range(10): stick(f'cr_cue{q}', (-.8 + q * .18, -.05, .35), (-.8 + q * .18, -.05, 1.75), .012, mat('BL_Cue', 0xd8b080, 0, .4, coat=.4), cr, 8)
    for k, x in enumerate((-2.3, 2.3)):
        sign(f'bl_score{k}', ['1번 30 : 26'], .9, .35, (x, Y1 - .07, 2.0), (20, 24, 20), (255, 200, 40), rt, res=(600, 230), emit=2)
    sign('bl_hall', ['KURO 당구장'], 2.2, .45, (X0 + .07, 0, 2.3), (30, 60, 40), (250, 240, 200), rt, rot=(0, 0, PI / 2), res=(1000, 200), emit=.8)
    # counter + vending + noodles
    ct = node('counter', rt, (X1 - .8, -3.0, 0), (0, 0, PI / 2))
    rbox('ct_body', (1.6, .6, 1.0), (0, 0, .5), M_walnut(), ct, .02)
    box('ct_top', (1.7, .7, .04), (0, 0, 1.02), mat('BL_CtTop', 0x1a1a1a, 0, .3, coat=.5), ct)
    for q in range(5): lathe(f'ramen{q}', [(0, 0), (.05, 0), (.06, .1), (.0, .1)], (-.6 + q * .14, 0, 1.04), mat(f'BL_Cup{q % 2}', (0xd82a2a, 0xf0a020)[q % 2], 0, .5), ct, 14)
    rbox('vending', (.9, .7, 1.8), (X1 - .5, 1.0, .9), mat('BL_Vend', 0xd82a2a, .2, .4, coat=.4), rt, .03)
    box('vending_window', (.02, .6, .9), (X1 - .955, 1.0, 1.2), glow('BL_VendWin', 0xf4fbff, 3), rt)
    # chairs + ashtray stands + TV
    for k, (x, y) in enumerate(((-4.4, 2.6), (-4.4, 1.0), (4.0, -1.0), (-4.4, -1.8), (0, -3.4))):
        c = node(f'pchair{k}', rt, (x, y, 0), (0, 0, (PI / 2 if x < 0 else -PI / 2) if y > -3 else PI))
        rbox(f'pc{k}_seat', (.44, .42, .04), (0, 0, .43), mat('BL_Plastic', 0x2a6ad0, 0, .4), c, .03)
        rbox(f'pc{k}_back', (.44, .04, .4), (0, .21, .68), mat('BL_Plastic', 0x2a6ad0, 0, .4), c, .03)
        for sx in (-1, 1):
            for sy in (-1, 1): stick(f'pc{k}_leg{sx}{sy}', (sx * .19, sy * .18, .42), (sx * .22, sy * .22, 0), .015, mat('BL_Plastic', 0x2a6ad0, 0, .4), c, 6)
    for k, (x, y) in enumerate(((-4.4, .2), (4.3, -.2))):
        stick(f'ash_pole{k}', (x, y, 0), (x, y, .7), .02, M_satin(), rt, 8)
        lathe(f'ash_top{k}', [(0, 0), (.12, 0), (.13, .04), (0, .04)], (x, y, .7), M_satin(), rt, 16)
    rbox('tv', (1.2, .06, .7), (X0 + .1, -2.0, 2.1), M_blackgloss(), rt, .01, rot=(0, 0, PI / 2))
    lights = node('room_lights', rt)
    for x in (-3, 0, 3): box(f'ceil_panel{x}', (.6, .6, .02), (x, -3.2, H - .01), glow('BL_Panel', 0xfff4e4, 6), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lamp_glows, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    b = balls[2]
    for o in b.children:
        p = tuple(o.location)
        if 'cue_ball' in o.name:
            clip(o, 'break', 'location', [(0, p), (.5, p), (.8, (p[0] + 1.05, p[1], 0)), (1.6, (p[0] + .7, p[1] + .2, 0)), (D_, (p[0] + .7, p[1] + .2, 0))])
        else:
            r_ = random.Random(hash(o.name) % 999); dx, dy = r_.uniform(-.9, .6), r_.uniform(-.5, .5)
            end = (max(-1.15, min(1.15, p[0] + dx)), max(-.6, min(.6, p[1] + dy)), 0)
            clip(o, 'break', 'location', [(0, p), (.8, p), (2.2, end), (D_, end)])
    return rt

for f in (motel_room, billiards): f.keep_origin = True
ASSETS = {'ka_set_motel_room': motel_room, 'ka_set_billiards': billiards}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
