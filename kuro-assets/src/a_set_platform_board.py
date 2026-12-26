"""Sets (HD upgrades of the old cutaway rooms ka_room_subway_platform / ka_room_meeting):
ka_set_subway_platform: KURO line underground platform (about 26 m long): a platform with tactile strip and screen doors
  (glass panels, sliding door pairs with LED headers), a track trench with rails and sleepers, an arriving six-door train car
  with lit windows, tiled walls and columns, ceiling light strips, a station-name sign, an arrival LED board, a line map,
  backlit adverts on the far wall, benches, a vending machine, bins and a stair up to the concourse.
  Clips: 'arrive' (train slows in and stops), 'doors' (screen doors and train doors open, then close), 'illuminate'.
ka_set_boardroom: executive boardroom (about 10 x 7 m): a walnut table for 14 with high-back leather chairs, nameplates,
  water bottles, glasses and laptops, a chairman's seat at the head, a video wall showing a results chart, a glass wall with
  a city view, a credenza, plants, carpet and linear ceiling lights.  Clips: 'illuminate', 'present' (the video wall changes slides).
All names fictional (KURO).  run: python3 a_set_platform_board.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont, Image, ImageDraw
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, window_wall, plant
from a_set_river_alley import skyline_png

PI = math.pi
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OFF = (.001, .001, .001)
def glow(name, col, s=8): return mat(name, col, 0, .2, emit=col, emit_s=s)
def sign_tex(lines, bg, fg, size, fs, font=FK):
    def fn(im, d):
        d.rectangle([0, 0, size[0], size[1]], fill=bg)
        n = len(lines)
        for i, t in enumerate(lines): d.text((size[0] / 2, size[1] * (i + .5) / n), t, font=ImageFont.truetype(font, fs), fill=fg, anchor='mm')
    return fn
def sign(name, lines, w, h, loc, bg, fg, parent, rot=(0, 0, 0), fs=None, emit=1.0, res=(900, 200)):
    lines = [lines] if isinstance(lines, str) else lines
    import hashlib
    hk = hashlib.md5(repr((lines, bg, fg, res, fs)).encode()).hexdigest()[:8]
    t = _tex(f'pb_{name}_{hk}.jpg', res, sign_tex(lines, bg, fg, res, fs or int(res[1] * .5 / len(lines))))
    return plane_uv(name, w, h, loc, mat('PB_' + name + '_' + hk, 0xffffff, 0, .4, tex=t, emit_tex=emit > 0, emit=0xffffff, emit_s=emit), parent, rot=rot)

def tile_tex(col, grout, n=8):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=grout); s = W // n; r = random.Random(col[0])
        for i in range(n):
            for j in range(n):
                k = r.uniform(-8, 8); c = tuple(max(0, min(255, int(v + k))) for v in col)
                d.rectangle([i * s + 2, j * s + 2, (i + 1) * s - 2, (j + 1) * s - 2], fill=c)
    return fn

def platform(rt):
    X0, X1 = -13, 13; PY0, PY1 = -4.5, 0.0; H = 3.6
    TY1 = 3.6; TZ = -1.15
    fl = mat('PB_PlatFloor', 0xffffff, 0, .3, tex=_tex('pb_floor.jpg', (512, 512), tile_tex((196, 192, 184), (150, 146, 140), 6)), coat=.4)
    uv_box(box('plat_floor', (X1 - X0, PY1 - PY0, .3), (0, (PY0 + PY1) / 2, -.15), fl, rt), 1.0)
    box('tactile', (X1 - X0, .3, .012), (0, -.75, .006), mat('PB_Tactile', 0xe8c020, 0, .6, ntex='asphalt_nrm.jpg', nstr=.6), rt)
    box('edge_strip', (X1 - X0, .12, .01), (0, -.12, .005), mat('PB_EdgeLine', 0xf4f0e8, 0, .5), rt)
    # track trench
    tm = mat('PB_Trench', 0x4a4a48, 0, .9, tex='concrete_col.jpg')
    uv_box(box('trench_floor', (X1 - X0 + 30, TY1, .3), (0, TY1 / 2, TZ - .15), tm, rt), 2.0)
    uv_box(box('trench_wall_near', (X1 - X0 + 30, .2, -TZ), (0, .1, TZ / 2), tm, rt), 2.0)
    mb = MB()
    for k in range(70): mb.box((.24, 2.4, .16), (-34 + k * .97, 1.8, TZ + .08), 0)
    for yy in (1.08, 2.52): mb.box((X1 - X0 + 30, .07, .16), (0, yy, TZ + .24), 1)
    mb.done('track', [mat('PB_Sleeper', 0x6a6662, 0, .9, tex='concrete_col.jpg'), mat('PB_Rail', 0x8a8a8e, .9, .35)], rt, uv=.5)
    # walls
    wt = mat('PB_WallTile', 0xffffff, 0, .25, tex=_tex('pb_walltile.jpg', (512, 512), tile_tex((232, 236, 232), (190, 194, 190), 8)), coat=.5)
    uv_box(box('wall_back', (X1 - X0, .2, H), (0, PY0 - .1, H / 2), wt, rt), 1.6)
    uv_box(box('wall_far', (X1 - X0 + 30, .2, H - TZ), (0, TY1 + .1, (H + TZ) / 2), wt, rt), 1.6)
    box('band_green', (X1 - X0, .02, .25), (0, PY0 + .01, 2.4), mat('PB_LineGreen', 0x2aa850, 0, .4), rt)
    box('ceiling', (X1 - X0 + 30, TY1 - PY0 + .2, .1), (0, (TY1 + PY0) / 2, H + .05), mat('PB_Ceil', 0x9aa0a6, .3, .6), rt)
    for s in (-1, 1): box(f'end_wall{s}', (.2, TY1 - PY0, H - TZ), (s * (X1 - X0 + 30) / 2, (TY1 + PY0) / 2, (H + TZ) / 2), tm, rt)
    # columns
    for k, x in enumerate((-9, -3, 3, 9)):
        uv_box(box(f'col{k}', (.6, .6, H), (x, -2.6, H / 2), wt, rt), 1.2)
        sign(f'col{k}_name', ['구로역', 'KURO Stn.'], .5, .45, (x, -2.6 - .305, 1.8), (20, 40, 80), (255, 255, 255), rt, rot=(0, 0, 0), res=(400, 360), emit=.6)
    # screen doors along y = 0
    sd = node('screen_doors', rt)
    gm = mat('PB_Glass', 0xe0ecf0, 0, .03, transm=.9, alpha=.2); fr = mat('PB_Frame', 0xb8bcc0, .8, .3)
    pitch = 5.0; doors_xs = [-10, -5, 0, 5, 10]
    box('sd_header', (X1 - X0, .25, .45), (0, -.05, 2.35), fr, sd)
    leaves = []
    x = X0
    while x < X1:
        nxt = min(X1, x + .9)
        if not any(abs((x + nxt) / 2 - dx) < 1.0 for dx in doors_xs):
            box(f'sd_panel{x:.1f}', (nxt - x - .04, .03, 2.1), ((x + nxt) / 2, -.05, 1.07), gm, sd)
            box(f'sd_post{x:.1f}', (.04, .06, 2.1), (x, -.05, 1.07), fr, sd)
        x = nxt
    for k, dx in enumerate(doors_xs):
        for s in (-1, 1):
            lf = node(f'sd_leaf{k}{s}', sd, (dx + s * .45, -.05, 0)); leaves.append((lf, s))
            box(f'sd_leaf{k}{s}_g', (.88, .03, 2.05), (0, 0, 1.05), gm, lf); box(f'sd_leaf{k}{s}_f', (.9, .05, .06), (0, 0, 2.08), fr, lf)
        sign(f'sd_led{k}', '구로 → 시청 방면', 1.6, .2, (dx, -.185, 2.35), (10, 10, 12), (255, 160, 40), sd, res=(800, 100), emit=2.0)
        box(f'sd_num{k}', (.16, .01, .16), (dx + 1.1, -.19, 1.9), mat('PB_DoorNum', 0xf0c020, 0, .4), sd)
    # train (six doors at the screen door positions)
    tr = node('train', rt, (0, 1.85, 0))
    bm = mat('PB_TrainBody', 0xe8eaec, .3, .35, coat=.6)
    rbox('car_body', (21, 3.0, 3.1), (0, 0, 1.55 + TZ * 0 - .05), bm, tr, .12)
    box('car_stripe', (21.05, 3.05, .22), (0, 0, 1.05), mat('PB_TrainStripe', 0x2aa850, 0, .4), tr)
    lit = glow('PB_TrainWin', 0xf4f0e0, 1.8)
    for k, dx in enumerate(doors_xs):
        box(f'car_door{k}', (1.4, .05, 2.0), (dx, -1.52, 1.0), mat('PB_TrainDoor', 0xd8dadc, .3, .4), tr)
        box(f'car_doorwin{k}', (1.0, .06, .7), (dx, -1.53, 1.5), lit, tr)
        if k < 4:
            box(f'car_win{k}', (3.0, .06, .9), (dx + 2.5, -1.53, 1.65), lit, tr)
    rbox('car_cab', (.3, 3.0, 2.9), (-10.6, 0, 1.5), mat('PB_TrainCab', 0x2a2e34, .2, .3), tr, .08)
    # station name sign + arrival board + map
    sign('station_sign', ['구로  KURO', '← 신도림   |   대림 →'], 3.2, .8, (0, PY0 + .015, 2.95), (20, 40, 80), (255, 255, 255), rt, rot=(0, 0, PI), res=(1000, 250), emit=.8)
    ab = node('arrival_board', rt, (-5.8, -1.6, 2.85))
    stick('ab_hang1', (-.6, 0, .25), (-.6, 0, .75), .008, M_chrome(), ab, 6); stick('ab_hang2', (.6, 0, .25), (.6, 0, .75), .008, M_chrome(), ab, 6)
    rbox('ab_box', (1.6, .12, .45), (0, 0, 0), M_blackmatte(), ab, .01)
    sign('ab_txt', ['시청행  곧 도착', '2분 후 다음 열차'], 1.5, .38, (0, -.065, 0), (8, 8, 10), (255, 170, 40), ab, res=(800, 200), emit=2.5)
    mp = _tex('pb_map.jpg', (900, 400), lambda im, d: (d.rectangle([0, 0, 900, 400], fill=(250, 250, 246)),
              [d.line([(60, 200), (840, 200)], fill=(42, 168, 80), width=14)] and None,
              [d.ellipse([60 + i * 130 - 14, 186, 60 + i * 130 + 14, 214], fill=(255, 255, 255), outline=(42, 168, 80), width=6) for i in range(7)] and None,
              [d.text((60 + i * 130, 250), n, font=ImageFont.truetype(FK, 26), fill=(30, 30, 30), anchor='mm') for i, n in enumerate(['신림', '구로', '대림', '신도림', '문래', '영등포', '시청'])] and None))
    plane_uv('line_map', 2.4, 1.05, (6.0, PY0 + .015, 1.6), mat('PB_Map', 0xffffff, 0, .5, tex=mp, emit_tex=True, emit=0xffffff, emit_s=.4), rt, rot=(0, 0, PI))
    # adverts on the far wall (backlit)
    ads = [('KURO 은행 청년 적금', (26, 90, 168)), ('KURO 마트 1+1', (208, 36, 44)), ('KURO 치킨', (240, 160, 30)), ('KURO 대학교', (60, 60, 120))]
    for k, (t, c) in enumerate(ads):
        x = -8 + k * 5.3
        box(f'ad{k}_frame', (3.1, .1, 1.7), (x, TY1 - .02, 1.6), M_satin(), rt)
        sign(f'ad{k}', [t], 3.0, 1.6, (x, TY1 - .08, 1.6), c, (255, 255, 255), rt, res=(900, 480), fs=90, emit=1.4)
    # benches, vending, bins, stairs
    for k, x in enumerate((-6, 0, 6)):
        g = node(f'bench{k}', rt, (x, -3.9, 0))
        for q in range(4): rbox(f'bench{k}_s{q}', (.5, .45, .05), (-.78 + q * .52, 0, .46), mat('PB_Seat', 0xc8ccd0, .7, .3), g, .02)
        box(f'bench{k}_rail', (2.1, .06, .06), (0, .05, .42), M_satin(), g)
        for s in (-1, 1): box(f'bench{k}_leg{s}', (.06, .4, .42), (s * .95, 0, .21), M_satin(), g)
    vm = node('vending', rt, (11.5, -3.9, 0))
    rbox('vm_body', (1.0, .8, 1.9), (0, 0, .95), mat('PB_Vend', 0xd02a30, 0, .4), vm, .02)
    box('vm_window', (.8, .02, 1.1), (0, -.41, 1.15), glow('PB_VendLit', 0xf8f4e8, 2.0), vm)
    vmb = MB(); r_ = random.Random(3)
    for row in range(5):
        for c in range(6): vmb.cyl(.03, .12, (-.32 + c * .13, -.36, .7 + row * .2), r_.randrange(4), 8)
    vmb.done('vm_cans', [mat('PB_Can0', 0xf0a020, .6, .3), mat('PB_Can1', 0x2a7ad0, .6, .3), mat('PB_Can2', 0xe8e8e8, .6, .3), mat('PB_Can3', 0x30a050, .6, .3)], vm, uv=0)
    for k, x in enumerate((-11.5, 2.2)):
        cyl(f'bin{k}', .22, .8, (x, -4.1, 0), mat('PB_Bin', 0x8a9096, .7, .35), rt, 20)
    st = node('stairs', rt, (-11.0, -3.5, 0))
    for k in range(10):
        uv_box(box(f'st{k}', (1.8, .3, .17), (0, .0 + k * .3 * 0 - k * .3 * 0, .085 + k * .17), fl, st), 1.0)
        bpy.data.objects[f'st{k}'].location = (0, -k * .0, .085 + k * .17); bpy.data.objects[f'st{k}'].location.x = k * .3 - 1.35
        bpy.data.objects[f'st{k}'].dimensions = (.3, 1.8, .17)
    sign('exit_sign', ['↑ 나가는 곳  Exit'], 1.6, .3, (-11.0, -2.5, 2.9), (240, 200, 30), (20, 20, 20), rt, res=(800, 150), emit=1.2)
    lights = node('lights', rt)
    for k in range(9): box(f'strip{k}', (2.4, .14, .04), (-10 + k * 2.5, -2.2, H - .02), glow('PB_Strip', 0xf6f8ff, 9), lights)
    for k in range(9): box(f'strip_t{k}', (2.4, .14, .04), (-10 + k * 2.5, 2.4, H - .02), glow('PB_Strip', 0xf6f8ff, 9), lights)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    keys = [(0, (45, 1.85, 0))]
    for i in range(1, 13):
        t = i / 12; keys.append((t * 6.0, (45 * (1 - t) ** 2, 1.85, 0)))
    clip(tr, 'arrive', 'location', keys)
    for lf, s in leaves:
        x0 = lf.location.x
        clip(lf, 'doors', 'location', [(0, (x0, -.05, 0)), (.5, (x0, -.05, 0)), (1.5, (x0 + s * .85, -.05, 0)), (4.0, (x0 + s * .85, -.05, 0)), (5.0, (x0, -.05, 0)), (5.5, (x0, -.05, 0))])
    for k, dx in enumerate(doors_xs):
        o = bpy.data.objects[f'car_door{k}']; w = bpy.data.objects[f'car_doorwin{k}']
        for ob in (o, w):
            l0 = tuple(ob.location)
            clip(ob, 'doors', 'location', [(0, l0), (.6, l0), (1.6, (l0[0], l0[1] + .12, l0[2])), (4.0, (l0[0], l0[1] + .12, l0[2])), (5.0, l0), (5.5, l0)])
    return rt

def exec_chair(name, parent, loc, rz, col=0x1a1410, hi=1.25):
    g = node(name, parent, loc, (0, 0, rz))
    lm = mat(f'PB_Leather{col:06x}', 0xffffff, 0, .35, tex='leather_black_col.jpg', ntex='leather_black_nrm.jpg', nstr=.5, coat=.3) if col == 0x1a1410 else mat(f'PB_Leather{col:06x}', 0xffffff, 0, .35, tex='leather_brown_col.jpg', ntex='leather_brown_nrm.jpg', nstr=.5, coat=.3)
    rbox(f'{name}_seat', (.56, .54, .11), (0, 0, .5), lm, g, .04)
    rbox(f'{name}_back', (.54, .1, hi - .55), (0, .27, .55 + (hi - .55) / 2), lm, g, .045, rot=(-.08, 0, 0))
    for s in (-1, 1):
        rbox(f'{name}_arm{s}', (.07, .42, .05), (s * .3, .02, .7), lm, g, .02)
        stick(f'{name}_armpost{s}', (s * .3, .0, .52), (s * .3, .02, .68), .014, M_chrome(), g, 8)
    cyl(f'{name}_post', .03, .38, (0, 0, .08), M_chrome(), g, 12)
    for k in range(5):
        a = k * 2 * PI / 5; stick(f'{name}_leg{k}', (0, 0, .09), (math.cos(a) * .32, math.sin(a) * .32, .05), .016, M_chrome(), g, 8)
        sphere(f'{name}_wheel{k}', .03, (math.cos(a) * .32, math.sin(a) * .32, .03), M_blackmatte(), g, 10, 8)
    return g

def boardroom(rt):
    X0, X1, Y0, Y1, H = -5, 5, -3.5, 3.5, 3.0
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('PB_Carpet', 0xffffff, 0, .9, tex='carpet_gray_col.jpg', ntex='carpet_gray_nrm.jpg', nstr=.6), rt), 1.5)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('PB_Ceil2', 0xf2f2ee, 0, .9), rt)
    wm = mat('PB_Wall2', 0xe4e0d8, 0, .7)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.15)
    wall('w_right', (X1, Y0), (X1, Y1), rt, [(5.6, 6.6, 0, 2.3)], z1=H, m=wm, t=.15)
    wall('w_front', (X0, Y0), (X1, Y0), rt, z1=H, m=mat('PB_WoodWall', 0xffffff, 0, .45, tex='wood_walnut_col.jpg'), t=.15)
    window_wall(rt, X0, X1, Y1, .05, H, 6, 'glass_wall')
    sky_png = os.path.join(TEX, 'ra_skyline.png'); skyline_png(sky_png)
    plane_uv('view_sky', 220, 80, (0, 90, 10), mat('PB_ViewSky', 0xffffff, 0, 1, tex=_tex('pb_sky.jpg', (1024, 372), lambda im, d: [d.line([(0, y), (1024, y)], fill=(int(120 + 80 * y / 372), int(160 + 60 * y / 372), int(210 + 30 * y / 372))) for y in range(372)] and None), emit_tex=True, emit=0xffffff, emit_s=.55), rt, rot=(0, 0, PI))
    plane_uv('view_city', 220, 44, (0, 80, 4), mat('PB_ViewCity', 0xffffff, 0, 1, tex='ra_skyline.png', tex_alpha=True, emit_tex=True, emit=0xffffff, emit_s=1.2, double=True), rt, rot=(0, 0, PI))
    # table
    tb = node('table', rt, (0, .3, 0))
    uv_box(rbox('table_top', (6.2, 1.7, .07), (0, 0, .75), M_walnut(), tb, .02), 1.5)
    box('table_inlay', (5.8, .5, .072), (0, 0, .752), mat('PB_Leather_inlay', 0x2a2420, 0, .5, ntex='leather_black_nrm.jpg', nstr=.4), tb)
    for s in (-1, 1): rbox(f'table_base{s}', (.5, 1.1, .7), (s * 2.0, 0, .36), M_walnut(), tb, .02)
    names = ['대표이사', '전무', '상무', '이사', '부장', '실장', '고문']
    for i in range(6):
        x = -2.55 + i * 1.02
        for sd in (-1, 1):
            exec_chair(f'chair{i}{sd}', rt, (x, .3 + sd * 1.25, 0), 0 if sd > 0 else PI)
            y = .3 + sd * .62
            box(f'np{i}{sd}', (.22, .03, .07), (x, y, .815), mat('PB_NP', 0x1a1a1c, 0, .3), rt, rot=(sd * -.3, 0, 0))
            cyl(f'bottle{i}{sd}', .032, .2, (x + .25, y - sd * .05, .785), mat('PB_Water', 0xd8ecf4, 0, .05, transm=.9, alpha=.35), rt, 14)
            cyl(f'glass{i}{sd}', .03, .1, (x + .36, y - sd * .05, .785), mat('PB_GlassCup', 0xe8f0f4, 0, .03, transm=.95, alpha=.25), rt, 14)
            if (i + sd) % 2 == 0:
                lp = node(f'laptop{i}{sd}', rt, (x, y + sd * .05, .79), (0, 0, 0 if sd < 0 else PI))
                rbox(f'laptop{i}{sd}_base', (.33, .23, .015), (0, 0, 0), M_satin(), lp, .004)
                lid = rbox(f'laptop{i}{sd}_lid', (.33, .012, .22), (0, .115, .11), M_satin(), lp, .004, rot=(-.25, 0, 0))
    exec_chair('chair_head', rt, (-3.6, .3, 0), -PI / 2, col=0x3a2416, hi=1.4)
    exec_chair('chair_foot', rt, (3.6, .3, 0), PI / 2)
    # video wall on the front wall
    vw = node('video_wall', rt, (0, Y0 + .1, 1.55))
    rbox('vw_frame', (3.6, .08, 2.05), (0, 0, 0), M_blackgloss(), vw, .01)
    def chart(title, vals, col):
        def fn(im, d):
            W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(14, 20, 34)); d.text((40, 30), title, font=ImageFont.truetype(FK, 54), fill=(255, 255, 255))
            for k, v in enumerate(vals):
                x = 120 + k * 150; d.rectangle([x, H_ - 80 - v * 4, x + 90, H_ - 80], fill=col); d.text((x + 45, H_ - 50), f'Q{k % 4 + 1}', font=ImageFont.truetype(FB, 30), fill=(200, 200, 210), anchor='mm')
            d.line([(100, H_ - 80), (W - 60, H_ - 80)], fill=(200, 200, 210), width=3)
        return fn
    slides = [('KURO 그룹 2026 실적', [40, 55, 62, 80, 76, 90], (60, 160, 255)), ('해외 매출 비중', [20, 30, 45, 52, 60, 71], (90, 210, 140)), ('신사업 투자 계획', [80, 60, 75, 40, 85, 95], (255, 170, 60))]
    scr = []
    for k, (t, v, c) in enumerate(slides):
        tx = _tex(f'pb_slide{k}.jpg', (1200, 680), chart(t, v, c))
        o = plane_uv(f'vw_slide{k}', 3.5, 1.97, (0, .045 + .001 * k, 0), mat(f'PB_Slide{k}', 0xffffff, 0, .3, tex=tx, emit_tex=True, emit=0xffffff, emit_s=1.4), vw, rot=(0, 0, PI))
        if k: o.scale = OFF
        scr.append(o)
    # credenza + plants
    cz = node('credenza', rt, (X0 + .3, .3, 0), (0, 0, PI / 2))
    uv_box(rbox('cz_body', (2.4, .5, .75), (0, 0, .375), M_walnut(), cz, .01), 1.2)
    cyl('cz_vase', .09, .35, (.8, 0, .75), mat('PB_Vase', 0xe8e4dc, 0, .2, coat=.6), cz, 20)
    box('cz_award', (.25, .08, .32), (-.6, 0, .91), mat('PB_Gold', 0xc8a050, .9, .25), cz)
    for k, (x, y) in enumerate(((X0 + .5, Y1 - .6), (X1 - .5, Y1 - .6), (X1 - .5, Y0 + .6))): plant(f'plant{k}', rt, (x, y, 0), 1.6)
    box('logo_wall', (1.6, .02, .3), (2.9, Y0 + .085, 2.55), mat('PB_LogoBrass', 0xc8a050, .9, .25), rt)
    sign('logo_txt', 'KURO GROUP', 1.5, .25, (2.9, Y0 + .097, 2.55), (200, 160, 80), (30, 24, 16), rt, rot=(0, 0, PI), res=(800, 130), emit=.3)
    lights = node('lights', rt)
    for k in range(3): box(f'lin{k}', (5.6, .08, .03), (0, -.4 + k * .7, H - .02), glow('PB_Lin', 0xfff4e0, 8), lights)
    for k in range(4): box(f'dl{k}', (.16, .16, .02), (-3.8 + k * 2.5, Y0 + .8, H - .01), glow('PB_DL', 0xfff0d8, 9), lights)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    d = 6.0
    for k, o in enumerate(scr):
        on = (1, 1, 1)
        if k == 0: keys = [(0, on), (2.0, on), (2.01, OFF), (d - .01, OFF), (d, on)]
        elif k == 1: keys = [(0, OFF), (2.0, OFF), (2.01, on), (4.0, on), (4.01, OFF), (d, OFF)]
        else: keys = [(0, OFF), (4.0, OFF), (4.01, on), (d - .01, on), (d, OFF)]
        clip(o, 'present', 'scale', keys)
    return rt

for f in (platform, boardroom): f.keep_origin = True
ASSETS = {'ka_set_subway_platform': platform, 'ka_set_boardroom': boardroom}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
