"""Walk-in sets: two Korean night-out rooms.
ka_set_noraebang: singing room (about 4 x 3.5 m): U-shaped vinyl sofa, glass table with drinks, tambourine and song book,
  big screen with lyrics and a beat bar, karaoke machine and remote, two wireless mics, speakers, mirror-ball and moving
  coloured spots, LED cove and a door with a glass panel.  Clips: 'party' (spots sweep, mirror ball spins, LEDs pulse), 'open'.
ka_set_bbq_hall: Korean barbecue restaurant hall (about 10 x 7 m): six steel tables with sunken round grills, pull-down silver
  extraction ducts, glowing coals, meat and side dishes, green bottles, aprons on hooks, menu strips on the wall, an open
  kitchen counter, red-and-white signs and pendant lights.  Clips: 'grill' (coals glow, smoke rises, ducts sway), 'illuminate'.
All names fictional (KURO).  run: python3 a_set_night_rooms.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, text_mesh, M_chrome, M_satin, M_blackgloss, M_blackmatte)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd2 import sculpt, E
from a_props_hd5 import puffs
from a_set_aptunit import wall, window_wall, M_glasw
from a_props_hd19 import M_steel

PI = math.pi
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OFF = (.001, .001, .001)

def glow(name, col, s=8): return mat(name, col, 0, .2, emit=col, emit_s=s)

# ================================================================ noraebang
def lyric_tex(im, d):
    W, H = im.size
    for y in range(H): d.line([(0, y), (W, y)], fill=(int(20 + 40 * y / H), int(10 + 20 * y / H), int(60 + 80 * y / H)))
    r = random.Random(2)
    for i in range(40):
        x, y = r.randint(0, W), r.randint(0, int(H * .7)); d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 255, 220))
    d.text((W / 2, 60), 'KURO STAR  ♪ 12345', font=ImageFont.truetype(FK, 44), fill=(255, 220, 80), anchor='mm')
    d.text((W / 2, H - 230), '너와 함께 걷던 그 밤', font=ImageFont.truetype(FK, 78), fill=(80, 200, 255), anchor='mm')
    d.text((W / 2, H - 120), '별빛이 쏟아지던 거리', font=ImageFont.truetype(FK, 78), fill=(255, 255, 255), anchor='mm')
    d.rectangle([W / 2 - 380, H - 290, W / 2 + 60, H - 278], fill=(255, 90, 160))
    d.text((60, H - 40), '♩ 128   KEY 0', font=ImageFont.truetype(FB, 30), fill=(200, 200, 200))

def noraebang(rt):
    W, D, H = 4.2, 3.6, 2.6
    box('floor', (W, D, .04), (0, 0, -.02), mat('NR_Floor', 0x2a1e2a, 0, .3, coat=.6), rt)
    box('ceiling', (W, D, .04), (0, 0, H + .02), mat('NR_Ceil', 0x14101c, 0, .8), rt)
    wm = mat('NR_Wall', 0x3a2a4a, 0, .6, ntex='fabric_gray_nrm.jpg', nstr=.8)
    wall('w_back', (-W / 2, D / 2), (W / 2, D / 2), rt, z1=H, m=wm)
    wall('w_left', (-W / 2, -D / 2), (-W / 2, D / 2), rt, z1=H, m=wm)
    wall('w_right', (W / 2, -D / 2), (W / 2, D / 2), rt, [(2.6, 3.4, 0, 2.05)], z1=H, m=wm)
    wall('w_front', (-W / 2, -D / 2), (W / 2, -D / 2), rt, z1=H, m=wm)
    # screen on the front wall (y = -D/2), facing +y
    rbox('screen_frame', (2.3, .06, 1.35), (0, -D / 2 + .1, 1.45), M_blackgloss(), rt, .01)
    plane_uv('screen', 2.2, 1.24, (0, -D / 2 + .135, 1.45), mat('NR_Lyrics', 0xffffff, 0, .2, tex=_tex('nr_lyrics.jpg', (1600, 900), lyric_tex), emit_tex=True, emit=0xffffff, emit_s=1.6), rt, rot=(0, 0, PI))
    rbox('cabinet', (2.4, .5, .6), (0, -D / 2 + .32, .3), M_blackgloss(), rt, .01)
    rbox('machine', (.5, .4, .14), (-.6, -D / 2 + .32, .67), mat('NR_Machine', 0x1a1a1e, .5, .3), rt, .01)
    box('machine_led', (.3, .005, .03), (-.6, -D / 2 + .52 + .0, .68), glow('NR_MachineLED', 0x40c0ff, 6), rt)
    for s in (-1, 1):
        rbox(f'speaker{s}', (.35, .3, .6), (s * 1.6, -D / 2 + .25, 1.9), M_blackmatte(), rt, .02)
        for k in range(2): cyl(f'woofer{s}{k}', .1 - k * .04, .02, (s * 1.6, -D / 2 + .4, 1.75 + k * .27), mat('NR_Cone', 0x2a2a2e, .3, .4), rt, 24, rot=(-PI / 2, 0, 0))
    # U sofa
    sm = mat('NR_Sofa', 0x8a1a3a, 0, .35, coat=.3)
    for k, (sz, loc) in enumerate((((W - .2, .6, .42), (0, D / 2 - .4, .21)), ((.6, D - 1.4, .42), (-W / 2 + .4, -.2 + .4, .21)), ((.6, D - 1.4, .42), (W / 2 - .4, -.2 + .1, .21)))):
        rbox(f'sofa_seat{k}', sz, loc, sm, rt, .06, 3)
    rbox('sofa_back_b', (W - .2, .18, .5), (0, D / 2 - .1, .66), sm, rt, .06, 3)
    rbox('sofa_back_l', (.18, D - 1.4, .5), (-W / 2 + .1, .2, .66), sm, rt, .06, 3)
    for k in range(6): box(f'tuft{k}', (.01, .005, .4), (-1.6 + k * .64, D / 2 - .195, .66), mat('NR_Tuft', 0x5a0a20, 0, .4), rt)
    # table + props
    rbox('table', (1.8, .8, .04), (0, .5, .5), mat('NR_TableGlass', 0x1a1a20, .2, .05, coat=1, transm=.3, alpha=.85), rt, .01)
    rbox('table_base', (1.6, .6, .46), (0, .5, .23), M_blackgloss(), rt, .01)
    rbox('songbook', (.3, .4, .04), (-.5, .6, .54), mat('NR_Book', 0xd82a6a, 0, .5), rt, .006, rot=(0, 0, .2))
    rbox('remote', (.08, .25, .03), (.1, .4, .535), M_blackmatte(), rt, .01)
    for k in range(2):
        mic = node(f'mic{k}', rt, (.4 + k * .25, .55, .53), (0, PI / 2 - .1, .3 * k))
        cyl(f'mic_body{k}', .022, .2, (0, 0, 0), mat(f'NR_Mic{k}', [0xe8e8ec, 0x2a2a2e][k], .6, .3), mic, 16)
        sphere(f'mic_head{k}', .035, (0, 0, .22), mat('NR_MicGrille', 0x8a8e92, .9, .4), mic, 16, 10)
        torus(f'mic_ring{k}', .022, .004, (0, 0, .18), glow(f'NR_MicLED{k}', [0x40ff80, 0xff4080][k], 5), mic, 16, 6)
    tamb = node('tambourine', rt, (-.2, .3, .55), (0, .15, 0))
    torus('tamb_ring', .11, .012, (0, 0, 0), mat('NR_Tamb', 0xf0c020, 0, .4), tamb, 32, 8)
    for k in range(5):
        a = k * 2 * PI / 5; cyl(f'jingle{k}', .018, .006, (math.cos(a) * .11, math.sin(a) * .11, 0), M_chrome(), tamb, 12, rot=(PI / 2, 0, a))
    for k in range(4):
        lathe(f'glass{k}', [(0, 0), (.03, 0), (.035, .1), (0, .1)], (-.7 + k * .35, .25 + (k % 2) * .15, .52), mat('NR_Glass', 0xf0f4f4, 0, .02, transm=.9, alpha=.3), rt, 16, close_top=False)
        cyl(f'drink{k}', .028, .06, (-.7 + k * .35, .25 + (k % 2) * .15, .525), mat(f'NR_Drink{k % 2}', [0xe8a020, 0x40a0e8][k % 2], 0, .05, transm=.6, alpha=.8), rt, 12)
    rbox('fruit_plate', (.4, .3, .02), (.6, .75, .53), mat('NR_Plate', 0xf4f4f0, 0, .3), rt, .01)
    for k in range(6): sphere(f'fruit{k}', .03, (.48 + (k % 3) * .1, .7 + (k // 3) * .1, .56), mat(f'NR_Fruit{k % 3}', [0xd82a2a, 0xf0a020, 0x8ac83a][k % 3], 0, .4), rt, 12, 8)
    # lights
    ball = node('mirrorball', rt, (0, .3, H - .35))
    stick('mb_rod', (0, 0, 0), (0, 0, .33), .006, M_satin(), ball, 6)
    sphere('mb_ball', .14, (0, 0, -.02), mat('NR_Mirror', 0xd8dce0, 1, .08), ball, 24, 14)
    leds = node('leds', rt)
    for k, (sz, loc) in enumerate((((W - .3, .03, .03), (0, D / 2 - .2, H - .1)), ((W - .3, .03, .03), (0, -D / 2 + .2, H - .1)), ((.03, D - .3, .03), (-W / 2 + .2, 0, H - .1)), ((.03, D - .3, .03), (W / 2 - .2, 0, H - .1)))):
        box(f'led{k}', sz, loc, glow(f'NR_LED{k}', [0xff2a8a, 0x2a8aff, 0x8a2aff, 0x2affa0][k], 10), leds)
    spots = []
    for k, (x, col) in enumerate(((-1.2, 0xff3a3a), (0, 0x3a8aff), (1.2, 0x3aff8a))):
        sp = node(f'spot{k}', rt, (x, -.6, H - .05))
        rbox(f'spot_body{k}', (.12, .12, .16), (0, 0, -.1), M_blackmatte(), sp, .02)
        cyl(f'spot_lens{k}', .045, .01, (0, 0, -.19), glow(f'NR_Spot{k}', col, 15), sp, 16)
        lathe(f'spot_beam{k}', [(0, 0), (.04, 0), (.35, -2.3), (0, -2.3)], (0, 0, -.19), mat(f'NR_Beam{k}', col, 0, .5, emit=col, emit_s=.08, alpha=.015, double=True), sp, 24, close_top=False)
        spots.append(sp)
    door = node('door', rt, (W / 2 + .02, .6, 0))
    rbox('door_leaf', (.05, .8, 2.04), (0, .4, 1.02), mat('NR_Door', 0x1a1a1e, .3, .4), door, .006)
    box('door_glass', (.055, .3, .6), (0, .4, 1.45), mat('NR_DoorGlass', 0x8a6aaa, 0, .05, transm=.6, alpha=.5), door)
    plane_uv('room_no', .3, .15, (W / 2 - .07, .2, 2.25), mat('NR_RoomNo', 0xffffff, 0, .3, tex=_tex('nr_room.jpg', (300, 150), lambda im, d: (d.rectangle([0, 0, 300, 150], fill=(20, 10, 30)), d.text((150, 75), 'ROOM 7', font=ImageFont.truetype(FB, 54), fill=(255, 80, 180), anchor='mm'))), emit_tex=True, emit=0xffffff, emit_s=2), rt, rot=(0, 0, -PI / 2))
    D_ = 4.0
    clip(ball, 'party', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 2 * PI))], linear=True)
    for k, sp in enumerate(spots):
        clip(sp, 'party', 'rotation_euler', [(t, (.5 * math.sin(t * 1.6 + k * 2), .5 * math.cos(t * 1.3 + k), 0)) for t in [i * .25 for i in range(17)]])
    clip(leds, 'party', 'scale', [(t, (1, 1, 1) if int(t * 4) % 2 == 0 else (1, 1, .3)) for t in [i * .25 for i in range(17)]])
    clip(door, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.4, (0, 0, -1.3)), (D_, (0, 0, -1.3))])

# ================================================================ bbq hall
def menu_strip(text, price):
    def f(im, d):
        W, H = im.size; d.rectangle([0, 0, W, H], fill=(250, 246, 236)); d.rectangle([0, 0, W, 12], fill=(200, 30, 30))
        d.text((W / 2, H * .42), text, font=ImageFont.truetype(FK, int(W * .42)), fill=(30, 30, 30), anchor='mm')
        d.text((W / 2, H * .85), price, font=ImageFont.truetype(FB, int(W * .2)), fill=(200, 30, 30), anchor='mm')
    return f

def bbq_table(name, rt, loc, r, grill_list, duct_list, smoke=True):
    g = node(name, rt, loc)
    rbox(f'{name}_top', (1.3, .85, .05), (0, 0, .7), mat('BB_Steel', 0xc8ccd0, .9, .3), g, .01)
    rbox(f'{name}_body', (1.2, .75, .66), (0, 0, .35), mat('BB_Body', 0x5a5e62, .6, .4), g, .01)
    cyl(f'{name}_well', .2, .06, (0, 0, .67), M_blackmatte(), g, 32)
    coals = node(f'{name}_coals', g, (0, 0, .7))
    for k in range(12):
        a = r.uniform(0, 2 * PI); rr = r.uniform(0, .15)
        sphere(f'{name}_coal{k}', .03, (math.cos(a) * rr, math.sin(a) * rr, 0), mat('BB_Coal', 0xff4a10, 0, .6, emit=0xff3a08, emit_s=2.5), coals, 8, 6, (1, 1, .6))
    grill_list.append(coals)
    torus(f'{name}_grate_ring', .2, .006, (0, 0, .735), M_steel(), g, 32, 6)
    for k in range(9): stick(f'{name}_grate{k}', (-.19 + k * .0475, -math.sqrt(max(.0, .04 - (-.19 + k * .0475) ** 2)), .735), (-.19 + k * .0475, math.sqrt(max(.0, .04 - (-.19 + k * .0475) ** 2)), .735), .003, M_steel(), g, 4)
    for k in range(5):
        sculpt(f'{name}_meat{k}', [E((-.12 + k * .06, r.uniform(-.08, .08), .75), 1, (.025, .07, .008))], g, mat('BB_Meat', 0xc86a5a, 0, .4, coat=.4), res=.004)
    for k in range(6):
        a = k * PI / 3 + .3
        cyl(f'{name}_dish{k}', .055, .012, (math.cos(a) * .42, math.sin(a) * .3, .725), M_steel(), g, 20)
        sculpt(f'{name}_side{k}', [E((math.cos(a) * .42, math.sin(a) * .3, .74), 1, (.04, .04, .012))], g, mat(f'BB_Side{k % 4}', [0xc84a2a, 0x4a8a3a, 0xe8d070, 0xf4f0e8][k % 4], 0, .5), res=.005)
    for k in range(2):
        lathe(f'{name}_bottle{k}', [(0, 0), (.033, 0), (.035, .14), (.03, .17), (.015, .2), (.013, .23), (0, .23)], (.5 - k * .1, .32, .725), mat('BB_Bottle', 0x1a8a3a, 0, .05, transm=.6, alpha=.8, coat=.5), g, 16)
    rbox(f'{name}_tongs', (.03, .3, .01), (.25, -.3, .73), M_steel(), g, .004)
    rbox(f'{name}_scissors', (.04, .2, .01), (.32, -.3, .73), M_steel(), g, .004)
    for k in range(4):
        x = (-.35 + (k % 2) * .7); y = (-.65 if k < 2 else .65)
        st = node(f'{name}_stool{k}', g, (x, y, 0))
        cyl(f'{name}_stool_seat{k}', .17, .06, (0, 0, .42), mat('BB_Stool', 0xb82a2a, 0, .4), st, 24)
        stick(f'{name}_stool_post{k}', (0, 0, 0), (0, 0, .42), .03, M_satin(), st, 8)
    duct = node(f'{name}_duct', rt, (loc[0], loc[1], 2.8))
    stick(f'{name}_duct_tube', (0, 0, 0), (0, 0, -1.0), .09, mat('BB_Duct', 0xd8dcdf, 1, .2), duct, 24)
    lathe(f'{name}_hood', [(.09, 0), (.1, -.05), (.32, -.35), (.33, -.37)], (0, 0, -1.0), mat('BB_Duct', 0xd8dcdf, 1, .2), duct, 40, close_top=False, close_bot=False)
    for k in range(5): torus(f'{name}_rib{k}', .095, .006, (0, 0, -.1 - k * .18), mat('BB_Duct', 0xd8dcdf, 1, .2), duct, 24, 6)
    duct_list.append(duct)
    if smoke: puffs(rt, (loc[0], loc[1], .82), 6, 4.0, .9, .05, f'grill{name[1:]}_', spread=.12)
    return g

def bbq_hall(rt):
    X0, X1, Y0, Y1, H = -5.0, 5.0, -3.5, 3.5, 2.8
    box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('BB_Floor', 0x8a6a4a, 0, .4, tex='wood_dark_col.jpg', coat=.3), rt)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('BB_Ceil', 0x5a5650, 0, .9), rt)
    wm = mat('BB_Wall', 0xe8dcc8, 0, .8, tex='concrete_col.jpg')
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=mat('BB_Brick', 0x9a5a3a, 0, .85, ntex='concrete_nrm.jpg', nstr=1.2))
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm)
    box('w_front_low', (X1 - X0, .12, .8), (0, Y0, .4), wm, rt)
    window_wall(rt, X0 + .06, X1 - .06, Y0, .82, H - .1, 6, 'win')
    box('wainscot', (X1 - X0, .02, .9), (0, Y1 - .07, .45), mat('BB_Wood', 0xffffff, 0, .5, tex='wood_walnut_col.jpg'), rt)
    r = random.Random(3); grills = []; ducts = []
    for k, (x, y) in enumerate(((-3.2, -1.6), (0, -1.6), (3.2, -1.6), (-3.2, 1.0), (0, 1.0), (3.2, 1.0))):
        bbq_table(f't{k}', rt, (x, y, 0), r, grills, ducts, smoke=(k in (0, 1, 4)))
    # menu strips on the back wall
    items = [('삼겹살', '15,000'), ('목살', '15,000'), ('항정살', '17,000'), ('갈비', '22,000'), ('된장찌개', '6,000'), ('냉면', '8,000'), ('공기밥', '1,000'), ('소주', '5,000')]
    for k, (a, b) in enumerate(items):
        plane_uv(f'menu{k}', .42, 1.1, (-3.6 + k * .55, Y1 - .085, 1.9), mat(f'BB_Menu{k}', 0xffffff, 0, .6, tex=_tex(f'bb_menu{k}.jpg', (210, 550), menu_strip(a, b))), rt)
    plane_uv('sign', 2.4, .5, (2.6, Y1 - .085, 2.25), mat('BB_Sign', 0xffffff, 0, .4, tex=_tex('bb_sign.jpg', (960, 200), lambda im, d: (d.rectangle([0, 0, 960, 200], fill=(200, 30, 30)), d.text((480, 100), 'KURO 숯불구이', font=ImageFont.truetype(FK, 110), fill=(255, 255, 255), anchor='mm'))), emit_tex=True, emit=0xffffff, emit_s=1.4), rt)
    for k in range(4):
        stick(f'apron_hook{k}', (X1 - .07, -2.5 + k * .4, 1.7), (X1 - .15, -2.5 + k * .4, 1.7), .006, M_satin(), rt, 6)
        sculpt(f'apron{k}', [E((X1 - .12, -2.5 + k * .4, 1.35), 1, (.02, .16, .32))], rt, mat(f'BB_Apron{k % 2}', [0x2a2a2e, 0x8a1a1a][k % 2], 0, .8), res=.01)
    kc = node('kitchen', rt, (X0 + .6, 2.6, 0))
    rbox('kc_counter', (.9, 1.6, 1.05), (0, 0, .525), M_steel(), kc, .01)
    rbox('kc_top', (.95, 1.65, .04), (0, 0, 1.07), mat('BB_Steel', 0xc8ccd0, .9, .3), kc, .006)
    for k in range(4):
        cyl(f'kc_bowl{k}', .08, .05, (.1, -.6 + k * .3, 1.1), M_steel(), kc, 20)
    lathe('kc_pot', [(0, 0), (.18, 0), (.19, .25), (0, .25)], (-.15, .4, 1.09), M_steel(), kc, 24, close_top=False)
    lights = node('lights', rt)
    for k, (x, y) in enumerate(((-3.2, -.3), (0, -.3), (3.2, -.3), (-1.6, 2.6), (1.6, 2.6))):
        stick(f'pend_wire{k}', (x, y, H), (x, y, 2.1), .003, M_blackmatte(), rt, 4)
        lathe(f'pend_shade{k}', [(0, .15), (.04, .15), (.18, 0), (.19, -.01)], (x, y, 1.95), mat('BB_Shade', 0x2a2a2a, .4, .5), rt, 24, close_bot=False)
        sphere(f'pend_bulb{k}', .05, (x, y, 1.96), mat('BB_Bulb', 0xfff0d0, 0, .2, emit=0xffd090, emit_s=40), lights, 16, 10)
    D_ = 4.0
    for k, c in enumerate(grills):
        clip(c, 'grill', 'scale', [(t, (1, 1, 1 + .12 * math.sin(t * 8 + k))) for t in [i * .25 for i in range(17)]])
    for k, dct in enumerate(ducts):
        clip(dct, 'grill', 'rotation_euler', [(t, (.015 * math.sin(t * 1.4 + k), .015 * math.cos(t * 1.1 + k), 0)) for t in [i * .5 for i in range(9)]])
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])

noraebang.keep_origin = True
bbq_hall.keep_origin = True
ASSETS = {'ka_set_noraebang': noraebang, 'ka_set_bbq_hall': bbq_hall}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
