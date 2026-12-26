"""Walk-in sets: a TV quiz-show stage, and a school cafeteria.
ka_set_quiz_show: KURO 퀴즈왕 studio stage (about 16 x 12 m): three contestant podiums with name screens and buzzers,
  a host lectern, an LED backdrop with the question, a glossy stage floor with a lit ring, lighting truss with moving
  heads, audience risers with seats and studio cameras.  Clips: 'illuminate', 'buzzer' (podium 2 lights up),
  'reveal' (the backdrop shows the answer).
ka_set_cafeteria: KURO 고등학교 급식실 (about 14 x 10 m): a stainless serving line with sneeze guard, food bins (rice,
  soup, kimchi, side dishes), stacks of steel trays, long tables with stools, a weekly menu board, water purifier,
  windows with daylight and a return station.  Clips: 'illuminate', 'lid' (soup pot lid lifts), 'tray' (a tray slides
  along the serving rail).
All names fictional (KURO).  run: python3 a_set_quiz_cafeteria.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def q_tex(answer):
    def fn(im, d):
        W, H_ = im.size
        for y in range(H_):
            t = y / H_; d.line([(0, y), (W, y)], fill=(int(20 + 40 * t), int(10 + 20 * t), int(80 + 60 * t)))
        d.rounded_rectangle([60, 60, W - 60, H_ * .55], 30, outline=(255, 210, 60), width=10, fill=(10, 10, 40))
        d.text((W / 2, H_ * .3), 'Q7. 조선의 네 번째 왕은?', font=ImageFont.truetype(FK, 72), fill=(255, 255, 255), anchor='mm')
        for i, o in enumerate(('① 태종', '② 세종', '③ 문종', '④ 세조')):
            x0 = 80 + (i % 2) * (W / 2 - 40); y0 = H_ * .6 + (i // 2) * 120
            hit = answer and i == 1
            d.rounded_rectangle([x0, y0, x0 + W / 2 - 120, y0 + 100], 20, fill=(240, 180, 30) if hit else (30, 40, 110), outline=(255, 255, 255), width=4)
            d.text((x0 + 40, y0 + 50), o, font=ImageFont.truetype(FK, 52), fill=(20, 20, 20) if hit else (255, 255, 255), anchor='lm')
    return fn

def quiz_show(rt):
    X0, X1, Y0, Y1, H = -8, 8, -6, 6, 7.0
    box('floor', (16, 12, .04), (0, 0, -.02), mat('QZ_Floor', 0x18181c, 0, .6), rt)
    box('ceiling', (16, 12, .04), (0, 0, H + .02), mat('QZ_Ceil', 0x0a0a0c, 0, .9), rt)
    wm = mat('QZ_Wall', 0x101014, 0, .8)
    for nm, a, b in (('w_back', (X0, Y1), (X1, Y1)), ('w_left', (X0, Y0), (X0, Y1)), ('w_right', (X1, Y0), (X1, Y1)), ('w_front', (X0, Y0), (X1, Y0))):
        wall(nm, a, b, rt, [], z1=H, m=wm, t=.2)
    # stage
    stg = node('stage', rt, (0, 2.0, 0))
    cyl('stage_disc', 5.0, .4, (0, 0, .2), mat('QZ_Stage', 0x1a1a3a, .3, .1, coat=1), stg, 64)
    torus('stage_ring', 5.0, .03, (0, 0, .4), glow('QZ_Ring', 0x40a0ff, 12), stg, 64, 6)
    torus('stage_ring2', 3.2, .02, (0, 0, .405), glow('QZ_Ring2', 0xffc040, 8), stg, 64, 6)
    # backdrop LED
    bd = node('backdrop', rt, (0, Y1 - .25, 0))
    box('bd_frame', (9.0, .2, 4.4), (0, .05, 3.4), M_blackmatte(), bd)
    qa = node('bd_q', bd); qb = node('bd_a', bd)
    plane_uv('bd_q_scr', 8.6, 4.0, (0, -.06, 3.4), mat('QZ_Q', 0xffffff, 0, .4, emit_tex=_tex('qz_q.jpg', (1400, 650), q_tex(False)), emit_s=3, tex='qz_q.jpg'), qa)
    plane_uv('bd_a_scr', 8.6, 4.0, (0, -.065, 3.4), mat('QZ_A', 0xffffff, 0, .4, emit_tex=_tex('qz_a.jpg', (1400, 650), q_tex(True)), emit_s=3, tex='qz_a.jpg'), qb)
    qb.scale = OFF
    sign('qz_logo', ['KURO 퀴즈왕'], 3.6, .8, (0, Y1 - .4, 6.1), (20, 10, 60), (255, 210, 60), rt, res=(1100, 244), emit=6)
    # podiums (face -y toward audience, contestants stand behind at +y)
    lit = None
    for k, x in enumerate((-2.6, 0, 2.6)):
        pd = node(f'podium{k}', stg, (x, -.8, .4))
        rbox(f'pd{k}_body', (1.2, .7, 1.05), (0, 0, .525), mat('QZ_Podium', 0x22224a, .4, .25, coat=1), pd, .06)
        box(f'pd{k}_strip', (1.22, .72, .04), (0, 0, 1.0), glow(f'QZ_PStrip{k}', (0xff4060, 0x40a0ff, 0x40ff90)[k], 6), pd)
        sign(f'qz_name{k}', [('도전자 1', '도전자 2', '도전자 3')[k], ('0점', '300점', '100점')[k]], .9, .45, (0, -.352, .55), (10, 10, 30), (255, 255, 255), pd, res=(500, 250), emit=4)
        cyl(f'pd{k}_buzzbase', .12, .05, (0, .1, 1.075), M_satin(), pd, 20)
        sphere(f'pd{k}_buzz', .1, (0, .1, 1.1), mat(f'QZ_Buzz{k}', 0xd82020, 0, .3, coat=1), pd, 16, 8, scale=(1, 1, .5))
        if k == 1:
            lit = node('pd_lit', pd)
            box('pd_lit_panel', (1.0, .02, .2), (0, -.362, .9), glow('QZ_Lit', 0xffd040, 14), lit)
            sphere('pd_lit_buzz', .105, (0, .1, 1.1), glow('QZ_LitBuzz', 0xff3020, 25), lit, 16, 8, scale=(1, 1, .5))
            lit.scale = OFF
    hl = node('lectern', stg, (3.6, 1.0, .4), (0, 0, -.9))
    rbox('hl_body', (.7, .5, 1.1), (0, 0, .55), mat('QZ_Lectern', 0xc8a040, .8, .3, coat=.6), hl, .05)
    box('hl_card', (.2, .28, .01), (0, -.05, 1.12), mat('QZ_Card', 0xf4f0e8, 0, .6), hl, rot=(.3, 0, 0))
    # truss with moving heads
    for x in (-6, 6):
        stick(f'truss_post{x}', (x, 0, 0), (x, 0, 6.2), .08, M_satin(), rt, 8)
    stick('truss_beam', (-6, 0, 6.2), (6, 0, 6.2), .08, M_satin(), rt, 8)
    stick('truss_beam2', (-6, 0, 5.9), (6, 0, 5.9), .05, M_satin(), rt, 8)
    lights = node('lights', rt)
    for q in range(7):
        x = -4.5 + q * 1.5
        cyl(f'mh_yoke{q}', .12, .25, (x, 0, 5.75), M_blackmatte(), rt, 12)
        cyl(f'mh_lens{q}', .1, .02, (x, -.05, 5.6), glow(f'QZ_MH{q % 3}', (0xff40a0, 0x40c0ff, 0xffe080)[q % 3], 40), lights, 16, rot=(.5, 0, 0))
    # audience risers
    for row in range(4):
        y = -2.4 - row * 1.0; z = row * .4
        box(f'riser{row}', (12, 1.0, z + .01), (0, y, (z + .01) / 2), mat('QZ_Riser', 0x2a2a30, 0, .7), rt)
        for q in range(14):
            x = -5.85 + q * .9
            rbox(f'seat{row}_{q}', (.5, .45, .08), (x, y, z + .45), mat('QZ_Seat', 0x8a1a2a, 0, .6), rt, .02)
            rbox(f'seatb{row}_{q}', (.5, .06, .45), (x, y - .22, z + .7), mat('QZ_Seat', 0x8a1a2a, 0, .6), rt, .02)
            stick(f'seatleg{row}_{q}', (x, y, z), (x, y, z + .42), .025, M_satin(), rt, 6)
    for k, (x, rz) in enumerate(((-4.5, -.4), (4.0, .4))):
        cm = node(f'tvcam{k}', rt, (x, -1.5, 0), (0, 0, rz))
        for a in range(3): stick(f'cm{k}_leg{a}', (0, 0, 1.0), (.4 * math.cos(a * 2.1), .4 * math.sin(a * 2.1), 0), .02, M_satin(), cm, 6)
        rbox(f'cm{k}_body', (.3, .6, .35), (0, 0, 1.3), M_blackmatte(), cm, .03)
        cyl(f'cm{k}_lens', .1, .3, (0, .4, 1.3), M_blackgloss(), cm, 16, rot=(PI / 2, 0, 0))
        box(f'cm{k}_tally', (.06, .02, .04), (0, .3, 1.5), glow('QZ_Tally', 0xff1a10, 10), cm)
    for x in (-4, 0, 4): cyl(f'wash{x}', .15, .03, (x, -1.0, H - .05), glow('QZ_Wash', 0xfff0e0, 120), lights, 16)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(lit, 'buzzer', 'scale', [(0, OFF), (1.0, OFF), (1.05, (1, 1, 1)), (1.3, OFF), (1.45, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(qa, 'reveal', 'scale', [(0, (1, 1, 1)), (2.0, (1, 1, 1)), (2.05, OFF), (D_, OFF)])
    clip(qb, 'reveal', 'scale', [(0, OFF), (2.0, OFF), (2.05, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

def menu_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(30, 70, 50))
    d.rectangle([10, 10, W - 10, H_ - 10], outline=(200, 170, 90), width=8)
    f = ImageFont.truetype(FK, 40); fh = ImageFont.truetype(FK, 54)
    d.text((W / 2, 60), '이번 주 식단표', font=fh, fill=(255, 245, 210), anchor='mm')
    days = [('월', '잡곡밥 · 미역국 · 제육볶음'), ('화', '카레라이스 · 계란국 · 깍두기'), ('수', '비빔밥 · 된장국 · 요구르트'), ('목', '짜장면 · 탕수육 · 단무지'), ('금', '치킨마요 · 어묵국 · 과일')]
    for i, (a, b) in enumerate(days):
        d.text((50, 140 + i * 62), a, font=f, fill=(255, 220, 120), anchor='lm'); d.text((120, 140 + i * 62), b, font=f, fill=(255, 255, 255), anchor='lm')

def cafeteria(rt):
    X0, X1, Y0, Y1, H = -7, 7, -5, 5, 3.4
    box('floor', (14, 10, .04), (0, 0, -.02), mat('CF_Floor', 0xffffff, 0, .35, tex=_tex('cf_tile.jpg', (512, 512), tile_tex((200, 196, 180), (160, 150, 130), 4)), coat=.4), rt)
    uv_box(rt.children[-1], 2.0)
    box('ceiling', (14, 10, .04), (0, 0, H + .02), mat('CF_Ceil', 0xf0f0ec, 0, .8), rt)
    wm = mat('CF_Wall', 0xf0ead8, 0, .8)
    wall('w_back', (X0, Y1), (X1, Y1), rt, [], z1=H, m=wm, t=.2)
    wall('w_left', (X0, Y0), (X0, Y1), rt, [(1.0 + q * 2.2, 2.6 + q * 2.2, .9, 2.6) for q in range(4)], z1=H, m=wm, t=.2)
    wall('w_right', (X1, Y0), (X1, Y1), rt, [], z1=H, m=wm, t=.2)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [(11.5, 13.0, 0, 2.3)], z1=H, m=wm, t=.2)
    for q in range(4): box(f'win_glass{q}', (.02, 1.6, 1.7), (X0, Y0 + 1.8 + q * 2.2, 1.75), mat('CF_Glass', 0xffffff, 0, .02, transm=1, alpha=.15), rt)
    plane_uv('outside', 30, 8, (X0 - 6, 0, 2.5), mat('CF_Out', 0xcfe4f0, 0, 1, emit=0xcfe4f0, emit_s=3), rt, rot=(0, 0, -PI / 2))
    box('wainscot', (14, .02, 1.0), (0, Y1 - .11, .5), mat('CF_Wains', 0x6a9a7a, 0, .5), rt)
    # serving line along the back wall
    sv = node('serving', rt, (0, Y1 - 1.3, 0))
    steel = mat('CF_Steel', 0xd0d4d8, .9, .28)
    box('sv_counter', (7.0, .9, .9), (0, 0, .45), steel, sv)
    box('sv_rail', (7.0, .3, .03), (0, -.6, .85), steel, sv)
    for x in (-3.3, 3.3): stick(f'sv_railpost{x}', (x, -.6, 0), (x, -.6, .84), .02, M_satin(), sv, 6)
    box('sv_guard', (7.0, .02, .5), (0, -.35, 1.25), mat('CF_Guard', 0xffffff, 0, .02, transm=1, alpha=.2), sv, rot=(.3, 0, 0))
    foods = [('rice', 0xf4f2ea), ('soup', 0xb04020), ('kimchi', 0xd03a20), ('side1', 0x6a9a3a), ('side2', 0xc89040), ('fruit', 0xf0c040)]
    pot_lid = None
    for k, (nm, c) in enumerate(foods):
        x = -2.9 + k * 1.15
        if nm == 'soup':
            cyl('soup_pot', .38, .4, (x, .05, 1.1), steel, sv, 24)
            cyl('soup_liq', .35, .02, (x, .05, 1.28), mat('CF_Soup', c, 0, .2, coat=.5), sv, 24)
            pot_lid = node('soup_lid', sv, (x, .05, 1.31))
            cyl('lid_disc', .4, .02, (0, 0, 0), steel, pot_lid, 24); sphere('lid_knob', .04, (0, 0, .03), M_blackmatte(), pot_lid, 10, 6)
        else:
            box(f'bin_{nm}', (.9, .55, .12), (x, .05, .86), steel, sv)
            box(f'food_{nm}', (.84, .5, .03), (x, .05, .93), mat(f'CF_Food_{nm}', c, 0, .6, ntex='fabric_gray_nrm.jpg', nstr=1.5), sv)
            rr = random.Random(k * 13)
            for q in range(9):
                sphere(f'food_{nm}_m{q}', rr.uniform(.09, .14), (x + rr.uniform(-.3, .3), .05 + rr.uniform(-.16, .16), .935), mat(f'CF_Food_{nm}', c, 0, .6, ntex='fabric_gray_nrm.jpg', nstr=1.5), sv, 10, 6, scale=(1, 1, rr.uniform(.25, .45)))
        stick(f'ladle{k}', (x + .2, -.15, .93), (x + .3, .1, 1.15), .008, M_satin(), sv, 6)
    ts = node('traystack', rt, (-4.6, Y1 - 1.9, 0))
    box('ts_cart', (.6, .45, .8), (0, 0, .4), steel, ts)
    for t in range(16): box(f'ts_tray{t}', (.48, .36, .015), (0, 0, .81 + t * .02), mat('CF_Tray', 0xc8ccd0, .9, .3), ts)
    moving = node('moving_tray', sv, (-3.2, -.6, .88))
    box('mt_tray', (.48, .36, .015), (0, 0, 0), mat('CF_Tray', 0xc8ccd0, .9, .3), moving)
    for q, (dx, dy, c) in enumerate(((-.13, .07, 0xf4f2ea), (.0, .07, 0xd03a20), (.13, .07, 0x6a9a3a))): cyl(f'mt_food{q}', .055, .015, (dx, dy, .012), mat(f'CF_TF{q}', c, 0, .6), moving, 12)
    cyl('mt_soup', .07, .03, (.1, -.08, .02), mat('CF_Soup', 0xb04020, 0, .2, coat=.5), moving, 14)
    plane_uv('menu', 2.2, 1.5, (4.6, Y1 - .11, 2.0), mat('CF_Menu', 0xffffff, 0, .6, tex=_tex('cf_menu.jpg', (900, 600), menu_tex)), rt)
    sign('cf_name', ['KURO 고등학교 급식실'], 3.0, .35, (-1.0, Y1 - .11, 2.8), (240, 234, 216), (30, 80, 60), rt, res=(1100, 128), emit=0)
    # tables + stools
    tm = mat('CF_Table', 0xe8e0c8, 0, .45, coat=.3)
    for r in range(3):
        for c in range(2):
            x = -3.5 + c * 6.0; y = -3.6 + r * 1.9
            tb = node(f'table{r}{c}', rt, (x, y, 0))
            box(f'tb{r}{c}_top', (4.2, .8, .04), (0, 0, .74), tm, tb)
            for sx in (-1.8, 1.8): box(f'tb{r}{c}_leg{sx}', (.06, .6, .72), (sx, 0, .36), M_satin(), tb)
            for q in range(6):
                for sy in (-1, 1):
                    cyl(f'stool{r}{c}{q}{sy}', .16, .04, (-1.75 + q * .7, sy * .65, .44), mat('CF_Stool', 0xd86a2a, 0, .5), tb, 14)
                    stick(f'stl{r}{c}{q}{sy}', (-1.75 + q * .7, sy * .65, 0), (-1.75 + q * .7, sy * .65, .42), .02, M_satin(), tb, 6)
            if r == 1 and c == 0:
                for q in range(3):
                    box(f'used_tray{q}', (.48, .36, .015), (-1.2 + q * 1.1, -.15, .77), mat('CF_Tray', 0xc8ccd0, .9, .3), tb)
                    cyl(f'used_rice{q}', .055, .015, (-1.33 + q * 1.1, -.08, .785), mat('CF_TF0', 0xf4f2ea, 0, .6), tb, 12)
    wp = node('purifier', rt, (X1 - .4, 2.5, 0), (0, 0, -PI / 2))
    rbox('wp_body', (.4, .45, 1.4), (0, 0, .7), mat('CF_White', 0xf4f4f2, 0, .4), wp, .04)
    box('wp_tap', (.1, .1, .05), (0, -.24, 1.0), M_chrome(), wp)
    rs = node('return', rt, (X1 - .5, -2.5, 0), (0, 0, -PI / 2))
    box('rs_counter', (2.0, .7, .9), (0, 0, .45), steel, rs)
    sign('cf_return', ['식판 반납'], .8, .2, (0, -.36, .7), (60, 120, 90), (255, 255, 255), rs, res=(400, 100), emit=0)
    lights = node('lights', rt)
    for x in (-5, -2.5, 0, 2.5, 5):
        for y in (-3, 0, 2.5): box(f'pan{x}{y}', (1.2, .3, .03), (x, y, H - .03), glow('CF_Panel', 0xfff8ec, 10), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    p = tuple(pot_lid.location)
    clip(pot_lid, 'lid', 'location', [(0, p), (.5, p), (1.5, (p[0] + .15, p[1], p[2] + .35)), (D_, (p[0] + .15, p[1], p[2] + .35))])
    clip(pot_lid, 'lid', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.5, (0, .9, 0)), (D_, (0, .9, 0))])
    pot_lid.location = p; pot_lid.rotation_euler = (0, 0, 0)
    p = tuple(moving.location)
    clip(moving, 'tray', 'location', [(0, p), (4.0, (p[0] + 6.2, p[1], p[2]))], linear=True)
    moving.location = p
    return rt

for f in (quiz_show, cafeteria): f.keep_origin = True
ASSETS = {'ka_set_quiz_show': quiz_show, 'ka_set_cafeteria': cafeteria}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
