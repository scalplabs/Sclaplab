"""Walk-in sets: a lottery shop, and a district community service centre.
ka_set_lotto: KURO 복권방 (about 5 x 4 m): a counter with a ticket terminal and a cash tray, a wall of winner posters
  ('1등 당첨 배출점'), a marking desk with slips and pens, scratch-card display, a wall TV showing the draw, a glowing
  'KURO 로또' sign, a lucky-pig statue and plastic stools.  Clips: 'illuminate', 'draw' (the TV draw balls change),
  'sign' (the sign blinks).
ka_set_civic: KURO동 행정복지센터 civil-affairs hall (about 12 x 9 m): a long counter with six numbered service windows
  and name plates, desk monitors, a queue display and ticket machine, waiting chairs, a forms desk with pens on
  chains, an unmanned document kiosk, notice boards, plants and an accessibility ramp sign.
  Clips: 'illuminate', 'queue' (the queue number advances), 'kiosk' (the kiosk screen wakes).
All names fictional (KURO).  run: python3 a_set_lotto_civic.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, exec_chair, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)

def draw_tex(nums):
    def fn(im, d):
        W, H_ = im.size
        for y in range(H_): d.line([(0, y), (W, y)], fill=(20, 30, int(90 + 60 * y / H_)))
        d.text((W / 2, 70), 'KURO 로또 제 1203회 추첨', font=ImageFont.truetype(FK, 46), fill=(255, 230, 120), anchor='mm')
        cols = [(240, 190, 30), (40, 120, 230), (220, 50, 50), (120, 120, 120), (60, 180, 70), (240, 190, 30)]
        for i, n in enumerate(nums):
            x = 110 + i * 130; y = 250
            d.ellipse([x - 55, y - 55, x + 55, y + 55], fill=cols[i] if n else (60, 60, 80), outline=(255, 255, 255), width=4)
            if n: d.text((x, y), str(n), font=ImageFont.truetype(FK, 60), fill=(255, 255, 255), anchor='mm')
    return fn

def poster_tex(i):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=((220, 30, 40), (240, 190, 30), (30, 90, 200))[i % 3])
        d.text((W / 2, H_ * .22), '축', font=ImageFont.truetype(FK, 90), fill=(255, 255, 255), anchor='mm')
        d.text((W / 2, H_ * .48), f'{i + 1}등 당첨', font=ImageFont.truetype(FK, 64), fill=(255, 255, 210), anchor='mm')
        d.text((W / 2, H_ * .7), '배출점', font=ImageFont.truetype(FK, 54), fill=(255, 255, 255), anchor='mm')
        d.text((W / 2, H_ * .88), f'제 {1150 + i * 13}회', font=ImageFont.truetype(FK, 36), fill=(255, 255, 255), anchor='mm')
    return fn

def lotto(rt):
    X0, X1, Y0, Y1, H = -2.5, 2.5, -2, 2, 2.6
    box('floor', (5, 4, .04), (0, 0, -.02), mat('LT_Floor', 0xffffff, 0, .4, tex=_tex('lt_tile.jpg', (512, 512), tile_tex((200, 196, 186), (150, 146, 136), 6)), coat=.3), rt)
    box('ceiling', (5, 4, .04), (0, 0, H + .02), mat('LT_Ceil', 0xf0f0ec, 0, .8), rt)
    wm = mat('LT_Wall', 0xf4ecd8, 0, .8)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.4, 1.4, 0, 2.1), (2.0, 4.6, .9, 2.2)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('front_glass', (2.6, .02, 1.3), (.8, Y0, 1.55), mat('LT_Glass', 0xffffff, 0, .02, transm=1, alpha=.15), rt)
    ct = node('counter', rt, (1.2, 1.2, 0))
    box('ct_body', (2.2, .6, 1.0), (0, 0, .5), mat('LT_Counter', 0x2a4a8a, .2, .4), ct)
    box('ct_top', (2.3, .7, .04), (0, 0, 1.02), mat('LT_Top', 0xe8e4dc, 0, .4), ct)
    rbox('terminal', (.45, .35, .25), (-.4, .05, 1.17), mat('LT_Term', 0xf0f0ee, 0, .4), ct, .03)
    box('term_scr', (.3, .01, .14), (-.4, -.13, 1.24), glow('LT_Scr', 0x5ab0ff, 3), ct, rot=(.3, 0, 0))
    box('ticket_out', (.12, .02, .1), (-.15, -.14, 1.12), mat('LT_Ticket', 0xf8f4e8, 0, .7), ct)
    box('cash_tray', (.3, .2, .03), (.3, -.2, 1.05), M_blackmatte(), ct)
    box('ct_glass', (2.2, .02, .6), (0, -.32, 1.35), mat('LT_Glass', 0xffffff, 0, .02, transm=1, alpha=.15), ct)
    sc = node('scratch', rt, (-.4, Y1 - .2, 0))
    box('sc_rack', (1.0, .1, .9), (0, 0, 1.6), mat('LT_Rack', 0xd8d8d4, .2, .5), sc)
    for q in range(12): box(f'scr_card{q}', (.14, .01, .2), (-.38 + (q % 6) * .15, -.06, 1.85 - (q // 6) * .3), mat(f'LT_Card{q % 4}', (0xf0c020, 0xd84a8a, 0x2aa86a, 0x3a7ad8)[q % 4], 0, .3, coat=.6), sc)
    for i in range(6):
        plane_uv(f'poster{i}', .5, .7, (X0 + .065, -1.4 + i * .55, 1.6), mat(f'LT_Poster{i}', 0xffffff, 0, .6, tex=_tex(f'lt_poster{i}.jpg', (300, 420), poster_tex(i))), rt, rot=(0, 0, PI / 2))
    md = node('markdesk', rt, (-1.6, -.4, 0), (0, 0, PI / 2))
    box('md_top', (1.6, .5, .04), (0, 0, 1.0), mat('LT_Top', 0xe8e4dc, 0, .4), md)
    box('md_body', (1.6, .4, .98), (0, .05, .49), mat('LT_Counter', 0x2a4a8a, .2, .4), md)
    for q in range(10): box(f'slip{q}', (.08, .19, .002), (-.6 + q * .13, -.05, 1.022), mat('LT_Slip', 0xf8e8e0, 0, .8), md, rot=(0, 0, .1 * (q % 3)))
    for q in range(3): stick(f'pen{q}', (-.5 + q * .5, -.15, 1.03), (-.4 + q * .5, -.1, 1.03), .005, mat('LT_Pen', 0xd82a2a, 0, .5), md, 4)
    tvn = node('tvset', rt, (1.2, Y1 - .09, 2.05))
    box('tvb', (1.1, .05, .65), (0, 0, 0), M_blackgloss(), tvn)
    da = node('draw_a', tvn); db = node('draw_b', tvn)
    plane_uv('tv_a', 1.04, .59, (0, -.027, 0), mat('LT_DrawA', 0xffffff, 0, .4, emit_tex=_tex('lt_draw_a.jpg', (900, 480), draw_tex([7, 13, 22, 0, 0, 0])), emit_s=2.5, tex='lt_draw_a.jpg'), da)
    plane_uv('tv_b', 1.04, .59, (0, -.028, 0), mat('LT_DrawB', 0xffffff, 0, .4, emit_tex=_tex('lt_draw_b.jpg', (900, 480), draw_tex([7, 13, 22, 31, 38, 44])), emit_s=2.5, tex='lt_draw_b.jpg'), db)
    db.scale = OFF
    sg = node('sign', rt)
    sign('lt_sign', ['KURO 로또 · 연금복권'], 2.2, .4, (.8, Y0 - .07, 2.35), (200, 20, 30), (255, 230, 80), sg, rot=(0, 0, 0), res=(1100, 200), emit=6)
    sign('lt_sign_in', ['1등 당첨 배출점'], 1.6, .3, (-.4, Y1 - .065, 2.35), (220, 30, 40), (255, 240, 200), rt, res=(800, 150), emit=1.5)
    pig = node('pig', rt, (2.0, 1.0, 1.04))
    sphere('pig_body', .1, (0, 0, .09), mat('LT_Gold', 0xe8c060, 1, .2), pig, 16, 12, scale=(1.3, 1, .9))
    sphere('pig_head', .06, (0, -.12, .12), mat('LT_Gold', 0xe8c060, 1, .2), pig, 12, 8)
    for q in range(3):
        cyl(f'stool{q}', .16, .04, (-1.0 + q * .6, -1.3, .45), mat('LT_Stool', 0xd82a2a, 0, .5), rt, 14)
        stick(f'stleg{q}', (-1.0 + q * .6, -1.3, 0), (-1.0 + q * .6, -1.3, .43), .02, M_satin(), rt, 6)
    lights = node('lights', rt)
    for x in (-1.2, 1.2): box(f'pan{x}', (1.1, .3, .03), (x, 0, H - .03), glow('LT_Panel', 0xfff8ec, 12), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(da, 'draw', 'scale', [(0, (1, 1, 1)), (1.8, (1, 1, 1)), (1.85, OFF), (D_, OFF)])
    clip(db, 'draw', 'scale', [(0, OFF), (1.8, OFF), (1.85, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(sg, 'sign', 'scale', [(t, (1, 1, 1) if int(t * 2) % 2 == 0 else OFF) for t in [i / 4 for i in range(17)]])
    return rt

def queue_tex(n):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(10, 14, 20))
        d.text((30, 40), '번호', font=ImageFont.truetype(FK, 40), fill=(170, 200, 230))
        d.text((W - 30, H_ / 2 + 10), f'{n:04d}', font=ImageFont.truetype(FK, 120), fill=(255, 90, 60), anchor='rm')
        d.text((30, H_ - 60), f'→ {n % 6 + 1}번 창구', font=ImageFont.truetype(FK, 40), fill=(120, 255, 140))
    return fn

def civic(rt):
    X0, X1, Y0, Y1, H = -6, 6, -4.5, 4.5, 3.2
    box('floor', (12, 9, .04), (0, 0, -.02), mat('CV_Floor', 0xffffff, 0, .3, tex=_tex('cv_tile.jpg', (512, 512), tile_tex((210, 206, 196), (170, 166, 156), 4)), coat=.5), rt)
    uv_box(rt.children[-1], 2.0)
    box('ceiling', (12, 9, .04), (0, 0, H + .02), mat('CV_Ceil', 0xf2f2ee, 0, .8), rt)
    wm = mat('CV_Wall', 0xeef0ec, 0, .8)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(5.0, 7.0, 0, 2.4)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    box('back_panel', (12, .02, 1.2), (0, Y1 - .085, 2.4), mat('CV_Panel', 0x2a6a5a, 0, .6), rt)
    sign('cv_name', ['KURO동 행정복지센터  민원실'], 4.4, .4, (0, Y1 - .1, 2.5), (42, 106, 90), (255, 255, 255), rt, res=(1400, 127), emit=0)
    # counter with windows along back
    ct = node('counter', rt, (0, 2.6, 0))
    box('ct_body', (10.5, .7, 1.0), (0, 0, .5), mat('CV_Counter', 0xe8e0d0, 0, .5), ct)
    box('ct_top', (10.6, .8, .04), (0, 0, 1.02), mat('CV_Top', 0x6a7a74, 0, .3, coat=.5), ct)
    for q in range(6):
        x = -4.4 + q * 1.76
        box(f'ct_div{q}', (.03, .6, .45), (x - .88, -.05, 1.26), mat('CV_Acryl', 0xffffff, 0, .02, transm=1, alpha=.2), ct)
        box(f'ct_shield{q}', (1.4, .02, .45), (x, -.25, 1.26), mat('CV_Acryl', 0xffffff, 0, .02, transm=1, alpha=.15), ct)
        sign(f'cv_win{q}', [f'{q + 1}번 창구', ('전입신고', '등·초본', '인감', '여권', '복지상담', '종합민원')[q]], .7, .32, (x, -.405, .75), (42, 106, 90), (255, 255, 255), ct, rot=(0, 0, 0), res=(420, 192), emit=0)
        box(f'mon{q}', (.45, .03, .3), (x, .15, 1.3), M_blackgloss(), ct)
        box(f'mon_scr{q}', (.42, .005, .27), (x, .134, 1.3), glow('CV_Mon', 0x6ab0ff, 2), ct)
        exec_chair(f'staff{q}', ct, (x, .8, 0), 0, 0x1a1410, 1.05)
        box(f'np{q}', (.25, .06, .07), (x + .45, -.3, 1.08), mat('CV_NP', 0xf4f4f0, 0, .5), ct)
    qd = node('queue', rt, (4.8, Y1 - .1, 1.9))
    box('qd_frame', (1.0, .05, .6), (0, 0, 0), M_blackmatte(), qd)
    qa = node('q_a', qd); qb = node('q_b', qd)
    plane_uv('qd_a', .94, .54, (0, -.027, 0), mat('CV_QA', 0xffffff, 0, .4, emit_tex=_tex('cv_q_a.jpg', (600, 340), queue_tex(127)), emit_s=2.5, tex='cv_q_a.jpg'), qa)
    plane_uv('qd_b', .94, .54, (0, -.028, 0), mat('CV_QB', 0xffffff, 0, .4, emit_tex=_tex('cv_q_b.jpg', (600, 340), queue_tex(128)), emit_s=2.5, tex='cv_q_b.jpg'), qb)
    qb.scale = OFF
    tm = node('ticket_machine', rt, (4.5, -2.0, 0))
    rbox('tm_body', (.45, .35, 1.3), (0, 0, .65), mat('CV_White', 0xf4f4f2, 0, .4), tm, .04)
    box('tm_btn', (.3, .02, .12), (0, -.18, 1.0), mat('CV_Green', 0x2aa86a, 0, .4), tm)
    sign('cv_tm', ['번호표'], .3, .1, (0, -.181, 1.18), (244, 244, 242), (30, 90, 70), tm, res=(300, 100), emit=0)
    for row in range(3):
        for q in range(6):
            x = -3.2 + q * .65 + (0 if q < 3 else .5)
            y = -.2 - row * 1.1
            c = node(f'wait{row}_{q}', rt, (x, y, 0))
            rbox(f'w{row}_{q}_s', (.5, .45, .05), (0, 0, .45), mat('CV_Chair', 0x3a7a6a, 0, .5), c, .02)
            rbox(f'w{row}_{q}_b', (.5, .05, .4), (0, -.22, .7), mat('CV_Chair', 0x3a7a6a, 0, .5), c, .02)
            stick(f'w{row}_{q}_l', (0, 0, 0), (0, 0, .43), .025, M_satin(), c, 6)
    fd = node('forms', rt, (X0 + .5, 0, 0), (0, 0, PI / 2))
    box('fd_top', (2.0, .6, .04), (0, 0, 1.0), mat('CV_Top', 0x6a7a74, 0, .3, coat=.5), fd)
    box('fd_body', (2.0, .5, .98), (0, .05, .49), mat('CV_Counter', 0xe8e0d0, 0, .5), fd)
    for q in range(8): box(f'form{q}', (.21, .3, .003), (-.85 + q * .24, .15, 1.025), mat('CV_Form', 0xf8f8f4, 0, .8), fd)
    for q in range(3): stick(f'chainpen{q}', (-.6 + q * .6, -.1, 1.03), (-.5 + q * .6, -.15, 1.03), .005, M_blackmatte(), fd, 4)
    ks = node('kiosk', rt, (X0 + .45, -2.6, 0), (0, 0, PI / 2))
    rbox('ks_body', (.6, .45, 1.6), (0, 0, .8), mat('CV_White', 0xf4f4f2, 0, .4), ks, .04)
    sign('cv_ks', ['무인민원발급기'], .5, .1, (0, -.23, 1.5), (244, 244, 242), (30, 90, 70), ks, res=(400, 80), emit=0)
    kso = node('ks_on', ks)
    box('ks_scr_on', (.4, .02, .32), (0, -.235, 1.15), glow('CV_KScr', 0x6ab0ff, 4), kso)
    box('ks_scr_off', (.4, .015, .32), (0, -.23, 1.15), M_blackgloss(), ks)
    kso.scale = OFF
    nb = node('notice', rt, (X1 - .08, 0, 1.6), (0, 0, -PI / 2))
    box('nb_board', (2.4, .03, 1.2), (0, 0, 0), mat('CV_Cork', 0xb08a5a, 0, .9), nb)
    r = random.Random(3)
    for q in range(7): box(f'nb_paper{q}', (.21, .01, .3), (-1.0 + q * .33, -.02, r.uniform(-.3, .3)), mat(f'CV_Paper{q % 3}', (0xf8f8f4, 0xf8f0c8, 0xd8f0f8)[q % 3], 0, .8), nb, rot=(0, r.uniform(-.1, .1), 0))
    plant('cv_plant_a', rt, (X0 + .5, Y1 - .5, 0)); plant('cv_plant_b', rt, (X1 - .5, Y1 - .5, 0))
    lights = node('lights', rt)
    for x in (-4, -1.3, 1.3, 4):
        for y in (-3, -.5, 2): box(f'pan{x}{y}', (1.2, .3, .03), (x, y, H - .03), glow('CV_CeilPanel', 0xf8fcff, 10), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(qa, 'queue', 'scale', [(0, (1, 1, 1)), (1.5, (1, 1, 1)), (1.55, OFF), (D_, OFF)])
    clip(qb, 'queue', 'scale', [(0, OFF), (1.5, OFF), (1.55, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(kso, 'kiosk', 'scale', [(0, OFF), (.8, OFF), (.85, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

for f in (lotto, civic): f.keep_origin = True
ASSETS = {'ka_set_lotto': lotto, 'ka_set_civic': civic}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
