"""Walk-in sets: chaebol chairman's office and police interrogation room (makjang-drama staples).
ka_set_chairman: top-floor chairman's office (about 12 x 9 m): a floor-to-ceiling glass wall with a night/day city view, a
  huge walnut desk with a leather throne chair, name plate, fountain pen set, a desk phone and a golf putter, a wall of
  bookshelves, a framed calligraphy panel, a leather sofa set with a low glass table, whisky decanter and glasses, a
  bonsai, a model of a fictional tower, a globe bar and ceiling coffers with cove light.  Clips: 'illuminate', 'swivel'
  (chair turns around to face the room), 'pour' (decanter tips).
ka_set_interrogation: interrogation room (about 4 x 3.5 m) with an observation room: a steel table with a bolt ring, two
  chairs, a desk lamp, files and a recorder, a camera in the corner, a one-way mirror into the dark observation room with
  a console, chairs and a monitor, a heavy door.  Clips: 'flicker' (overhead light), 'swing' (lamp swings), 'illuminate'.
All names fictional (KURO).  run: python3 a_set_chair_interro.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd2 import sculpt, E
from a_set_aptunit import wall, window_wall, plant
from a_set_river_alley import skyline_png

PI = math.pi
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OFF = (.001, .001, .001)

def glow(name, col, s=8): return mat(name, col, 0, .2, emit=col, emit_s=s)
def sign_tex(text, bg, fg, size=(900, 200), fs=100, font=FK):
    return lambda im, d: (d.rectangle([0, 0, size[0], size[1]], fill=bg), d.text((size[0] / 2, size[1] / 2), text, font=ImageFont.truetype(font, fs), fill=fg, anchor='mm'))
def M_walnut(): return mat('CI_Walnut', 0xffffff, 0, .35, tex='wood_walnut_col.jpg', coat=.6)
def M_leather(col=0x2a1a14): return mat(f'CI_Leather{col:06x}', col, 0, .35, coat=.4, ntex='fabric_gray_nrm.jpg', nstr=.4)

def throne_chair(name, parent, loc, rz):
    base = node(name, parent, loc, (0, 0, rz))
    for k in range(5):
        a = k * 2 * PI / 5; stick(f'{name}_leg{k}', (0, 0, .08), (math.cos(a) * .38, math.sin(a) * .38, .05), .025, M_chrome(), base, 8)
    cyl(f'{name}_post', .04, .4, (0, 0, .08), M_chrome(), base, 12)
    top = node(f'{name}_top', base, (0, 0, .48))
    lm = M_leather()
    rbox(f'{name}_seat', (.66, .62, .16), (0, 0, .05), lm, top, .06, 3)
    rbox(f'{name}_back', (.66, .16, 1.0), (0, .32, .62), lm, top, .07, 3, rot=(-.12, 0, 0))
    for j in range(4): box(f'{name}_tuft{j}', (.6, .01, .012), (0, .235, .3 + j * .2), mat('CI_Tuft', 0x1a0e0a, 0, .4), top, rot=(-.12, 0, 0))
    rbox(f'{name}_head', (.5, .14, .22), (0, .38, 1.2), lm, top, .06, 3, rot=(-.12, 0, 0))
    for s in (-1, 1): rbox(f'{name}_arm{s}', (.12, .55, .12), (s * .38, 0, .3), lm, top, .05, 3)
    return top

def chairman(rt):
    X0, X1, Y0, Y1, H = -6, 6, -4.5, 4.5, 3.4
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('CI_Floor', 0xffffff, 0, .25, tex='wood_dark_col.jpg', coat=.7), rt), 1.4)
    rbox('rug', (5.0, 3.6, .015), (-2.5, -1.2, .008), mat('CI_Rug', 0x6a2a2a, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1.2), rt, .005)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('CI_Ceil', 0xece6da, 0, .9), rt)
    for i in range(4):
        for j in range(3):
            box(f'coffer{i}{j}', (2.4, 2.4, .12), (-4.5 + i * 3, -3 + j * 3, H - .06), mat('CI_Coffer', 0xd8d0c0, 0, .8), rt)
    cove = node('cove', rt)
    for s in (-1, 1):
        box(f'cove_x{s}', (X1 - X0 - .4, .04, .03), (0, s * (Y1 - .25), H - .14), glow('CI_Cove', 0xffd8a0, 5), cove)
        box(f'cove_y{s}', (.04, Y1 - Y0 - .4, .03), (s * (X1 - .25), 0, H - .14), glow('CI_Cove', 0xffd8a0, 5), cove)
    wm = mat('CI_Wall', 0xd8cfc0, 0, .7, ntex='fabric_gray_nrm.jpg', nstr=.5)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.15)
    wall('w_right', (X1, Y0), (X1, Y1), rt, [(5.8, 7.4, 0, 2.6)], z1=H, m=wm, t=.15)
    wall('w_front', (X0, Y0), (X1, Y0), rt, z1=H, m=wm, t=.15)
    # glass wall at +y
    window_wall(rt, X0, X1, Y1, .05, H, 6, 'glass_wall')
    box('glass_sill', (X1 - X0, .3, .05), (0, Y1 - .15, .025), M_walnut(), rt)
    sky_png = os.path.join(TEX, 'ra_skyline.png'); skyline_png(sky_png)
    plane_uv('view_sky', 220, 80, (0, 90, 10), mat('CI_ViewSky', 0xffffff, 0, 1, tex=_tex('ci_sky.jpg', (1024, 372), lambda im, d: [d.line([(0, y), (1024, y)], fill=(int(30 + 60 * y / 372), int(40 + 70 * y / 372), int(80 + 90 * y / 372))) for y in range(372)] and None), emit_tex=True, emit=0xffffff, emit_s=.9), rt, rot=(0, 0, PI))
    plane_uv('view_city', 220, 44, (0, 80, -12), mat('CI_ViewCity', 0xffffff, 0, 1, tex='ra_skyline.png', tex_alpha=True, emit_tex=True, emit=0xffffff, emit_s=1.6, double=True), rt, rot=(0, 0, PI))
    # desk zone at +x side facing -x? Desk in front of glass wall, facing -y (room)
    dx, dy = 2.6, 2.4
    uv_box(rbox('desk_top', (3.2, 1.3, .08), (dx, dy, .78), M_walnut(), rt, .02), 1.2)
    rbox('desk_front', (3.1, .06, .72), (dx, dy - .6, .38), M_walnut(), rt, .01)
    for s in (-1, 1): rbox(f'desk_ped{s}', (.6, 1.2, .74), (dx + s * 1.25, dy, .37), M_walnut(), rt, .01)
    box('desk_inlay', (3.0, .02, .05), (dx, dy - .64, .65), mat('CI_Brass', 0xc8a050, .9, .25), rt)
    top = throne_chair('throne', rt, (dx, dy + 1.0, 0), PI)
    rbox('name_plate', (.6, .12, .14), (dx, dy - .45, .89), M_blackgloss(), rt, .01, rot=(-.3, 0, 0))
    plane_uv('name_plate_t', .56, .1, (dx, dy - .51, .89), mat('CI_NamePlate', 0xffffff, 0, .3, tex=_tex('ci_plate.jpg', (560, 100), sign_tex('회장  KURO', (20, 20, 22), (220, 180, 90), (560, 100), 52))), rt, rot=(-.3, 0, 0))
    rbox('pen_stand', (.25, .12, .05), (dx - .8, dy - .2, .845), M_blackgloss(), rt, .01)
    for k in range(2): stick(f'pen{k}', (dx - .85 + k * .1, dy - .2, .87), (dx - .82 + k * .1, dy - .15, 1.05), .006, mat('CI_Pen', 0x1a1a1a, .5, .2), rt, 8)
    rbox('desk_phone', (.25, .2, .07), (dx + .9, dy - .1, .855), M_blackgloss(), rt, .02)
    rbox('desk_folder', (.4, .3, .02), (dx + .2, dy - .1, .83), M_leather(0x3a2a1a), rt, .005)
    lathe('desk_lamp_base', [(0, 0), (.1, 0), (.03, .05), (.02, .45), (0, .45)], (dx - 1.2, dy + .3, .82), mat('CI_Brass', 0xc8a050, .9, .25), rt, 20)
    lathe('desk_lamp_shade', [(0, .2), (.06, .2), (.16, 0), (.15, -.01)], (dx - 1.2, dy + .3, 1.1), mat('CI_Shade', 0x1a3a2a, 0, .4, emit=0x2a5a3a, emit_s=.5), rt, 24, close_top=False)
    stick('putter_shaft', (dx + 1.9, dy - .4, .02), (dx + 1.75, dy - .5, .9), .008, M_chrome(), rt, 6)
    rbox('putter_head', (.1, .03, .03), (dx + 1.92, dy - .4, .02), M_chrome(), rt, .005)
    # bookshelves on the right wall (x = X1), facing -x
    for k in range(4):
        bx = X1 - .2; by = -3.2 + k * 1.3
        rbox(f'shelf_frame{k}', (.4, 1.25, 3.0), (bx, by, 1.5), M_walnut(), rt, .01)
        for j in range(5):
            z = .3 + j * .6
            box(f'shelf_board{k}{j}', (.38, 1.2, .03), (bx - .01, by, z), M_walnut(), rt)
            r = random.Random(k * 10 + j)
            yy = by - .55
            while yy < by + .5:
                w = r.uniform(.03, .06); hh = r.uniform(.22, .36)
                col = r.choice((0x6a1a1a, 0x1a2a4a, 0x2a3a2a, 0x8a6a3a, 0x1a1a1a, 0xc8b890))
                box(f'sbook{k}{j}_{int(yy * 1000)}', (.22, w, hh), (bx - .05, yy + w / 2, z + .015 + hh / 2), mat(f'CI_Book{col:06x}', col, 0, .6), rt)
                yy += w + .004
    # calligraphy panel on the left wall facing +x
    rbox('callig_frame', (.06, 2.0, 1.1), (X0 + .1, 1.2, 1.9), M_walnut(), rt, .01)
    plane_uv('callig', 1.86, .96, (X0 + .135, 1.2, 1.9), mat('CI_Callig', 0xffffff, 0, .6, tex=_tex('ci_callig.jpg', (930, 480), lambda im, d: (d.rectangle([0, 0, 930, 480], fill=(240, 232, 214)), d.text((465, 240), '天下一品', font=ImageFont.truetype(FK, 200), fill=(30, 26, 22), anchor='mm')))), rt, rot=(0, 0, PI / 2))
    # sofa set
    sm = M_leather(0x3a2418)
    for k, (x, y, rz, w) in enumerate(((-2.5, -3.2, 0, 2.6), (-4.6, -1.2, -PI / 2, 2.0), (-.4, -1.2, PI / 2, 2.0))):
        g = node(f'sofa{k}', rt, (x, y, 0), (0, 0, rz))
        rbox(f'sofa_seat{k}', (w, .85, .42), (0, 0, .21), sm, g, .07, 3)
        rbox(f'sofa_back{k}', (w, .22, .45), (0, -.4, .62), sm, g, .07, 3)
        for s in (-1, 1): rbox(f'sofa_arm{k}{s}', (.2, .85, .2), (s * (w / 2 - .1), 0, .55), sm, g, .06, 3)
    rbox('coffee_glass', (1.6, .9, .03), (-2.5, -1.2, .42), mat('CI_TableGlass', 0x1a1a20, .2, .03, coat=1, transm=.4, alpha=.85), rt, .01)
    rbox('coffee_base', (1.4, .7, .4), (-2.5, -1.2, .2), mat('CI_Brass', 0xc8a050, .9, .25), rt, .01)
    dec = node('decanter', rt, (-2.8, -1.2, .435))
    lathe('decanter_m', [(0, 0), (.08, 0), (.09, .1), (.04, .2), (.025, .26), (.03, .28), (0, .28)], (0, 0, 0), mat('CI_Crystal', 0xf4f8f8, 0, .02, transm=.95, alpha=.25), dec, 24)
    cyl('decanter_whisky', .075, .09, (0, 0, .005), mat('CI_Whisky', 0xb86a1a, 0, .05, transm=.5, alpha=.85), dec, 20)
    for k in range(2):
        lathe(f'tumbler{k}', [(0, 0), (.04, 0), (.042, .09), (0, .09)], (-2.4 + k * .2, -1.1, .435), mat('CI_Crystal', 0xf4f8f8, 0, .02, transm=.95, alpha=.25), rt, 16, close_top=False)
        cyl(f'tumbler_w{k}', .038, .03, (-2.4 + k * .2, -1.1, .437), mat('CI_Whisky', 0xb86a1a, 0, .05, transm=.5, alpha=.85), rt, 16)
        rbox(f'ice{k}', (.03, .03, .03), (-2.4 + k * .2, -1.1, .47), mat('CI_Ice', 0xe8f4ff, 0, .05, transm=.8, alpha=.6), rt, .006)
    # bonsai, tower model, globe
    lathe('bonsai_pot', [(0, 0), (.22, 0), (.25, .14), (0, .14)], (X0 + .5, -3.8, .0), mat('CI_Pot', 0x2a3a5a, 0, .2, coat=.8), rt, 4)
    tube('bonsai_trunk', [(X0 + .5, -3.8, .14), (X0 + .58, -3.75, .35), (X0 + .45, -3.8, .55), (X0 + .55, -3.85, .7)], .03, mat('CI_Bark', 0x5a3a2a, 0, .8), rt, 8)
    for k in range(5): sculpt(f'bonsai_leaf{k}', [E((X0 + .35 + k * .08, -3.8 + (k % 2) * .1, .6 + (k % 3) * .08), 1, (.12, .1, .05))], rt, mat('CI_Leaf', 0x2a5a2a, 0, .7), res=.012)
    rbox('model_base', (.8, .8, .9), (X0 + .7, 3.6, .45), M_walnut(), rt, .01)
    box('model_case', (.78, .78, .9), (X0 + .7, 3.6, 1.35), mat('CI_Case', 0xf0f4f4, 0, .02, transm=.9, alpha=.15), rt)
    for k in range(5): box(f'model_tower{k}', (.18 - k * .02, .18 - k * .02, .16), (X0 + .7, 3.6, .98 + k * .16), mat('CI_Model', 0xc8d8e8, .5, .2), rt)
    globe = node('globe', rt, (X1 - 1.0, Y0 + .8, 0))
    for k in range(3): stick(f'globe_leg{k}', (math.cos(k * 2.1) * .25, math.sin(k * 2.1) * .25, 0), (0, 0, .5), .015, M_walnut(), globe, 6)
    sphere('globe_ball', .28, (0, 0, .85), mat('CI_Globe', 0xc8b880, 0, .4, coat=.6), globe, 24, 16)
    torus('globe_ring', .31, .01, (0, 0, .85), mat('CI_Brass', 0xc8a050, .9, .25), globe, 32, 6).rotation_euler = (PI / 2, .4, 0)
    door = node('door', rt, (X1 - .05, 2.0, 0))
    rbox('door_leaf', (.06, 1.5, 2.55), (0, -.75, 1.275), M_walnut(), door, .01)
    stick('door_handle', (-.06, -1.35, .9), (-.06, -1.35, 1.3), .015, mat('CI_Brass', 0xc8a050, .9, .25), door, 8)
    D_ = 4.0
    clip(cove, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(top, 'swivel', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (2.2, (0, 0, PI)), (D_, (0, 0, PI))])
    clip(dec, 'pour', 'rotation_euler', [(0, (0, 0, 0)), (.8, (0, 0, 0)), (1.8, (0, 1.3, 0)), (2.8, (0, 1.3, 0)), (3.6, (0, 0, 0)), (D_, (0, 0, 0))])

# ================================================================ interrogation
def interrogation(rt):
    W, D, H = 4.0, 3.5, 2.7
    box('floor', (W + 3, D, .04), (1.5, 0, -.02), mat('IR_Floor', 0x5a5a5c, 0, .6, ntex='concrete_nrm.jpg', nstr=.6), rt)
    box('ceiling', (W + 3, D, .04), (1.5, 0, H + .02), mat('IR_Ceil', 0x8a8a8c, 0, .8), rt)
    wm = mat('IR_Wall', 0x8a8e88, 0, .8, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=.8)
    acoustic = mat('IR_Acoustic', 0x6a6e6a, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1.5)
    wall('w_back', (-W / 2, D / 2), (W / 2 + 3, D / 2), rt, z1=H, m=wm, t=.15)
    wall('w_front', (-W / 2, -D / 2), (W / 2 + 3, -D / 2), rt, [(.6, 1.6, 0, 2.1)], z1=H, m=wm, t=.15)
    wall('w_left', (-W / 2, -D / 2), (-W / 2, D / 2), rt, z1=H, m=acoustic, t=.15)
    wall('w_far', (W / 2 + 3, -D / 2), (W / 2 + 3, D / 2), rt, z1=H, m=wm, t=.15)
    # partition with one-way mirror at x = W/2
    wall('w_mirror', (W / 2, -D / 2), (W / 2, D / 2), rt, [(.5, 3.0, .9, 2.0)], z1=H, m=wm, t=.15)
    plane_uv('one_way', 2.5, 1.1, (W / 2 - .08, 0, 1.45), mat('IR_OneWay', 0x9aa0a4, .9, .05, alpha=.72), rt, rot=(0, 0, -PI / 2))
    # table + chairs
    rbox('table_top', (1.4, .8, .04), (-.2, 0, .74), mat('IR_Steel', 0xb8bcc0, .8, .35), rt, .01)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'table_leg{sx}{sy}', (-.2 + sx * .65, sy * .35, 0), (-.2 + sx * .65, sy * .35, .73), .02, mat('IR_Steel', 0xb8bcc0, .8, .35), rt, 8)
    torus('cuff_ring', .04, .008, (-.2, .1, .77), M_chrome(), rt, 16, 6).rotation_euler = (PI / 2, 0, 0)
    for k, (x, rz) in enumerate(((-1.2, -PI / 2), (.8, PI / 2))):
        g = node(f'ir_chair{k}', rt, (x, 0, 0), (0, 0, rz))
        cm = mat('IR_Chair', 0x2a2a2c, .4, .4)
        rbox(f'irc_seat{k}', (.44, .42, .04), (0, 0, .45), cm, g, .01)
        rbox(f'irc_back{k}', (.42, .03, .4), (0, .2, .7), cm, g, .01)
        for sx in (-1, 1):
            for sy in (-1, 1): stick(f'irc_l{k}{sx}{sy}', (sx * .18, sy * .18, 0), (sx * .18, sy * .18, .44), .012, M_satin(), g, 6)
    for k in range(3): rbox(f'ir_file{k}', (.24, .32, .02), (.1 + k * .03, -.15, .77 + k * .02), mat(f'IR_File{k}', [0xd8c890, 0x3a5a8a, 0xf4f4f0][k], 0, .6), rt, .004, rot=(0, 0, .1 * k))
    rbox('recorder', (.16, .08, .04), (-.6, .25, .78), M_blackmatte(), rt, .01)
    cyl('recorder_led', .006, .005, (-.6, .21, .8), glow('IR_RecLED', 0xff2a1a, 10), rt, 8, rot=(PI / 2, 0, 0))
    lamp = node('hang_lamp', rt, (-.2, 0, H))
    stick('hl_wire', (0, 0, 0), (0, 0, -.9), .004, M_blackmatte(), lamp, 4)
    lathe('hl_shade', [(0, .12), (.03, .12), (.22, 0), (.23, -.01)], (0, 0, -1.02), mat('IR_Shade', 0x3a4a3a, .4, .5), lamp, 24, close_bot=False)
    lit = node('lamp_lit', lamp)
    sphere('hl_bulb', .05, (0, 0, -1.02), glow('IR_Bulb', 0xfff0d0, 120), lit, 12, 8)
    sphere('ir_cam', .06, (-W / 2 + .15, D / 2 - .15, H - .1), mat('IR_Cam', 0x1a1a1e, .2, .1, coat=1), rt, 16, 8, (1, 1, .7))
    cyl('ir_cam_led', .008, .005, (-W / 2 + .19, D / 2 - .19, H - .14), glow('IR_RecLED', 0xff2a1a, 10), rt, 8)
    # observation room
    rbox('obs_console', (.6, 2.4, .8), (W / 2 + .5, 0, .4), M_blackmatte(), rt, .01)
    for k in range(2):
        rbox(f'obs_monitor{k}', (.05, .5, .32), (W / 2 + .7, -.5 + k * 1.0, 1.05), M_blackgloss(), rt, .01)
        plane_uv(f'obs_scr{k}', .46, .28, (W / 2 + .67, -.5 + k * 1.0, 1.05), mat('IR_ObsScr', 0xffffff, 0, .2, tex=_tex('ir_scr.jpg', (460, 280), lambda im, d: (d.rectangle([0, 0, 460, 280], fill=(20, 26, 22)), d.text((20, 20), 'CAM 01  REC ●', font=ImageFont.truetype(FB, 24), fill=(255, 60, 60)), d.rectangle([120, 120, 340, 200], outline=(120, 140, 120), width=3))), emit_tex=True, emit=0xffffff, emit_s=1.0), rt, rot=(0, 0, -PI / 2))
    for k in range(2):
        g = node(f'obs_chair{k}', rt, (W / 2 + 1.5, -.6 + k * 1.2, 0), (0, 0, -PI / 2))
        cm = mat('IR_Chair', 0x2a2a2c, .4, .4)
        rbox(f'obsc_seat{k}', (.44, .42, .04), (0, 0, .45), cm, g, .01)
        rbox(f'obsc_back{k}', (.42, .03, .4), (0, .2, .7), cm, g, .01)
        cyl(f'obsc_post{k}', .03, .43, (0, 0, .02), M_chrome(), g, 8)
    obs_light = node('obs_light', rt)
    box('obs_lamp', (.4, .4, .02), (W / 2 + 1.5, 0, H - .02), glow('IR_ObsLamp', 0x6a8aff, 6), obs_light)
    door = node('door', rt, (.6, -D / 2, 0))
    rbox('door_leaf', (1.0, .06, 2.08), (.5, 0, 1.04), mat('IR_Door', 0x5a6a6a, .6, .4), door, .01)
    box('door_window', (.25, .07, .3), (.5, 0, 1.6), mat('IR_DoorGlass', 0xc8d8e0, 0, .05, transm=.6, alpha=.5), door)
    stick('door_handle', (.85, -.06, 1.0), (.85, -.09, 1.0), .02, M_satin(), door, 8)
    D_ = 4.0
    clip(lit, 'flicker', 'scale', [(t, OFF if t in (.6, .7, 2.1, 2.15, 2.3) else (1, 1, 1)) for t in [round(i * .05, 2) for i in range(81)]])
    clip(lamp, 'swing', 'rotation_euler', [(t, (.12 * math.sin(t * 2 * PI / 2.0) * math.exp(-t * .3), .06 * math.cos(t * 2 * PI / 2.3), 0)) for t in [i * .125 for i in range(33)]])
    clip(lit, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])

chairman.keep_origin = True
interrogation.keep_origin = True
ASSETS = {'ka_set_chairman': chairman, 'ka_set_interrogation': interrogation}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
