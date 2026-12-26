"""Sets: a highway rest-stop food court, and a live streamer's room.
ka_set_rest_stop: KURO 휴게소 (서울방향) food court (20 x 14 m): five food stalls with lit menu boards and kitchen
  backs (noodles, pork cutlet, Korean set meals, snacks, walnut cakes), order kiosks, a pickup-number board, rows
  of tables and chairs, a water purifier and tray return, a souvenir shelf and a glass front onto the car park.
  Clips: 'illuminate', 'pickup' (pickup number changes), 'steam' (noodle-pot steam rises).
ka_set_streamer: KURO LIVE streamer's room (4 x 3.5 m): desk with three monitors (stream, chat, dashboard), RGB
  keyboard, mouse, mic on a boom arm, webcam, ring light, gaming chair, acoustic foam, LED strips, a KURO LIVE
  neon, a figure shelf, a bean bag and an ON AIR light over the door.  Clips: 'illuminate', 'onair' (ON AIR blinks,
  LED strips swap colour), 'donation' (an alert pops on the stream screen).
All names fictional (KURO).  run: python3 a_set_reststop_streamer.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, exec_chair, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def num_tex(nums):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(8, 10, 14))
        f = ImageFont.truetype(FK, 40); fb = ImageFont.truetype(FK, 120)
        d.text((W / 2, 40), '음식이 나왔습니다  PICK UP', font=f, fill=(255, 210, 60), anchor='mm')
        for i, n in enumerate(nums):
            x = W * (i + .5) / len(nums); d.text((x, H_ * .6), str(n), font=fb, fill=(255, 255, 255) if i else (80, 255, 120), anchor='mm')
    return fn

def rest_stop(rt):
    X0, X1, Y0, Y1, H = -10, 10, -7, 7, 4.5
    box('floor', (20, 14, .04), (0, 0, -.02), mat('RS_Floor', 0xffffff, 0, .3, tex=_tex('rs_floor.jpg', (512, 512), tile_tex((196, 190, 180), (160, 154, 146), 4)), coat=.7), rt)
    from kit import uv_box; uv_box(rt.children[-1], 1.2)
    box('ceiling', (20, 14, .04), (0, 0, H + .02), mat('RS_Ceil', 0xe8e8e4, 0, .8), rt)
    wm = mat('RS_Wall', 0xd8d2c6, 0, .8)
    wall('w_back', (X0, Y1), (X1, Y1), rt, [], z1=H, m=wm, t=.15)
    wall('w_left', (X0, Y0), (X0, Y1), rt, [], z1=H, m=wm, t=.15)
    wall('w_right', (X1, Y0), (X1, Y1), rt, [(5, 7, 0, 2.4)], z1=H, m=wm, t=.15)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [(1, 19, .5, 3.8)], z1=H, m=wm, t=.15)
    glass = mat('RS_Glass', 0xeef4f8, 0, .03, transm=.95, alpha=.2, double=True)
    box('front_glass', (18, .02, 3.3), (0, Y0, 2.15), glass, rt)
    for q in range(10): box(f'mullion{q}', (.08, .12, 3.3), (-9 + q * 2, Y0, 2.15), M_satin(), rt)
    # outside: parking lines and a few lamp posts
    out = node('outside', rt)
    box('lot', (40, 20, .02), (0, Y0 - 10.5, -.01), mat('RS_Asphalt', 0x2a2a2c, 0, .8, ntex='concrete_nrm.jpg', nstr=.4), out)
    for q in range(14): box(f'pline{q}', (.12, 5, .005), (-13 + q * 2.6, Y0 - 6, .005), mat('RS_Line', 0xf0f0f0, 0, .6), out)
    for q, x in enumerate((-8, 0, 8)):
        stick(f'lamp_post{q}', (x, Y0 - 12, 0), (x, Y0 - 12, 7), .08, M_satin(), out, 8)
        box(f'lamp_head{q}', (1.2, .4, .15), (x, Y0 - 12, 7), glow('RS_LotLamp', 0xfff0d8, 6), out)
    # food stalls on the back wall
    stalls = [('우동·라면', ['얼큰 우동  5,500', '김치 라면  4,500', '어묵 우동  6,000']), ('돈까스', ['왕 돈까스  9,500', '치즈 돈까스  10,500', '함박 스테이크  9,000']),
              ('한식', ['제육 덮밥  8,500', '된장 찌개  8,000', '소고기 국밥  9,500']), ('분식', ['떡볶이  4,500', '김밥  3,500', '라볶이  6,000']),
              ('호두과자', ['호두과자 소  5,000', '호두과자 대  10,000', '알감자  4,000'])]
    steel = mat('RS_Steel', 0xc8ccd0, .8, .3); steam_puffs = []
    for k, (nm, menu) in enumerate(stalls):
        x = -8 + k * 4
        st = node(f'stall{k}', rt, (x, Y1 - 1.0, 0))
        box(f'st{k}_counter', (3.6, .7, 1.0), (0, -.6, .5), mat('RS_Counter', 0x6a4a32, 0, .5), st)
        box(f'st{k}_top', (3.7, .8, .04), (0, -.6, 1.02), steel, st)
        box(f'st{k}_back', (3.6, .1, 2.6), (0, .9, 1.3), steel, st)
        box(f'st{k}_hood', (3.0, .7, .5), (0, .5, 2.3), steel, st)
        for p in range(3): cyl(f'st{k}_pot{p}', .22, .3, (-1.0 + p * 1.0, .3, 1.15), steel, st, 16)
        box(f'st{k}_bench', (3.4, .6, .9), (0, .35, .45), steel, st)
        sign(f'rs_stall{k}', [nm], 3.4, .55, (0, -.98, 3.35), (180, 30, 30) if k % 2 == 0 else (30, 60, 140), (255, 255, 255), st, rot=(0, 0, 0), res=(700, 110), emit=3)
        sign(f'rs_menu{k}', menu, 3.0, .9, (0, .84, 3.0), (30, 26, 22), (255, 236, 200), st, rot=(0, 0, 0), res=(700, 220), emit=2)
        for q in range(4): rbox(f'st{k}_tray{q}', (.42, .3, .02), (-1.2 + q * .8, -.6, 1.05), mat('RS_Tray', 0x8a3a2a, 0, .4), st, .01)
        if k == 0:
            for p in range(3):
                for q in range(3):
                    s = sphere(f'steam{p}_{q}', .2, (-1.0 + p * 1.0 + x, Y1 - 1.0 + .3, 1.4 + q * .25), mat('RS_Steam', 0xffffff, 0, .9, alpha=.07), rt, 10, 6)
                    steam_puffs.append(s)
    # kiosks and pickup board
    for q in range(3):
        kz = node(f'kiosk{q}', rt, (-2.5 + q * 1.4, 2.5, 0))
        rbox(f'kz{q}_body', (.55, .12, 1.7), (0, 0, .85), mat('RS_Kiosk', 0xf2f2f2, .1, .3), kz, .03)
        box(f'kz{q}_scr', (.45, .01, .75), (0, -.065, 1.2), glow('RS_KioskScr', 0xf0a040, 2.5), kz)
        sign(f'rs_kiosk_lbl{q}', ['주문하기'], .4, .12, (0, -.07, .7), (240, 240, 240), (200, 60, 30), kz, res=(300, 90), emit=0)
    pb = node('pickup', rt, (X1 - .12, 3.2, 2.7), (0, 0, -PI / 2))
    box('pb_frame', (3.0, .08, .9), (0, 0, 0), M_blackgloss(), pb)
    n1 = node('pb_n1', pb); n2 = node('pb_n2', pb)
    plane_uv('pb_scr1', 2.9, .8, (0, -.045, 0), mat('RS_Pick1', 0xffffff, 0, .4, emit_tex=_tex('rs_pick1.jpg', (1000, 280), num_tex([217, 214, 212, 209])), emit_s=2, tex='rs_pick1.jpg'), n1)
    plane_uv('pb_scr2', 2.9, .8, (0, -.046, 0), mat('RS_Pick2', 0xffffff, 0, .4, emit_tex=_tex('rs_pick2.jpg', (1000, 280), num_tex([218, 217, 214, 212])), emit_s=2, tex='rs_pick2.jpg'), n2)
    n2.scale = OFF
    # tables
    tm = mat('RS_Table', 0xe8e2d4, 0, .4, coat=.4); cm = mat('RS_Chair', 0x3a6a8a, 0, .4)
    for i in range(5):
        for j in range(3):
            x, y = -8 + i * 4, -4.6 + j * 2.4
            box(f't{i}{j}_top', (1.4, .8, .04), (x, y, .74), tm, rt)
            cyl(f't{i}{j}_post', .04, .72, (x, y, .36), M_satin(), rt, 8)
            cyl(f't{i}{j}_foot', .3, .02, (x, y, .01), M_satin(), rt, 16)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    cx, cy = x + sx * .4, y + sy * .62
                    box(f'c{i}{j}{sx}{sy}_s', (.42, .4, .04), (cx, cy, .45), cm, rt)
                    box(f'c{i}{j}{sx}{sy}_b', (.42, .04, .4), (cx, cy + sy * .2, .68), cm, rt)
                    for lx in (-1, 1): stick(f'c{i}{j}{sx}{sy}_l{lx}', (cx + lx * .18, cy, 0), (cx + lx * .18, cy, .44), .012, M_satin(), rt, 4)
    # water purifier and tray return
    rbox('purifier', (.45, .45, 1.3), (X1 - .4, 2.0, .65), mat('RS_Purif', 0xf4f4f4, .1, .3), rt, .04)
    for q in range(6): cyl(f'cup{q}', .035, .09, (X1 - .4, 1.7 + q * .1, 1.33), mat('RS_Cup', 0xffffff, 0, .4), rt, 10)
    box('tray_return', (2.4, .6, 1.1), (X1 - .4, -1.0, .55), steel, rt, rot=(0, 0, PI / 2))
    sign('rs_return', ['식기 반납'], 1.2, .25, (X1 - .1, -1.0, 1.6), (40, 90, 60), (255, 255, 255), rt, rot=(0, 0, PI / 2), res=(500, 110), emit=1)
    # souvenir shelf and signs
    for r_ in range(4):
        box(f'shelf{r_}', (.45, 4.0, .03), (X0 + .3, -1.0, .4 + r_ * .45), mat('RS_Shelf', 0xb89a70, 0, .5), rt)
        for q in range(10): rbox(f'gift{r_}_{q}', (.25, .3, .28), (X0 + .3, -2.8 + q * .4, .56 + r_ * .45), mat(f'RS_Gift{(q + r_) % 4}', (0xd84a3a, 0xf0c040, 0x4a8ad8, 0x6ab04a)[(q + r_) % 4], 0, .5), rt, .02)
    sign('rs_name', ['KURO 휴게소 (서울방향)'], 5.0, .6, (X0 + .09, 2.5, 3.4), (20, 60, 120), (255, 255, 255), rt, rot=(0, 0, PI / 2), res=(1100, 130), emit=2)
    sign('rs_gift_sign', ['특산품 · 기념품'], 2.0, .3, (X0 + .09, -1.0, 2.4), (240, 236, 226), (120, 60, 30), rt, rot=(0, 0, PI / 2), res=(600, 90), emit=0)
    for q, x in enumerate((-7, 7)): plant(f'plant{q}', rt, (x, Y0 + .6, 0))
    lights = node('lights', rt)
    for x in (-7.5, -2.5, 2.5, 7.5):
        for y in (-4, 0, 3.5): box(f'cl{x}{y}', (1.2, .6, .03), (x, y, H - .03), glow('RS_Panel', 0xfff6e8, 9), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(n1, 'pickup', 'scale', [(0, (1, 1, 1)), (1.8, (1, 1, 1)), (1.85, OFF), (D_, OFF2)])
    clip(n2, 'pickup', 'scale', [(0, OFF), (1.8, OFF), (1.85, (1, 1, 1)), (D_, (1, 1, 1))])
    rr = random.Random(4)
    for s in steam_puffs:
        p = tuple(s.location); ph = rr.uniform(0, 1.3)
        ks = []; ks2 = []
        for i in range(17):
            t = i / 4; u = ((t + ph) % 1.3) / 1.3
            ks.append((t, (p[0] + .1 * math.sin(t * 3 + ph), p[1], p[2] + u * 1.0))); ks2.append((t, tuple([.6 + 1.2 * u] * 3)))
        clip(s, 'steam', 'location', ks); clip(s, 'steam', 'scale', ks2)
    return rt

def stream_tex(im, d):
    W, H_ = im.size; f = ImageFont.truetype(FK, 26); fb = ImageFont.truetype(FK, 40)
    for y in range(H_):
        c = int(30 + 60 * y / H_); d.line([(0, y), (W, y)], fill=(c, int(c * .6), 120 - c // 2))
    rr = random.Random(7)
    for _ in range(14):
        x, y, s = rr.randint(0, W), rr.randint(60, H_ - 60), rr.randint(20, 90)
        d.polygon([(x, y - s), (x + s, y + s), (x - s, y + s)], fill=(rr.randint(60, 200), rr.randint(60, 200), rr.randint(120, 255)))
    d.rectangle([0, 0, W, 50], fill=(10, 10, 14)); d.text((14, 8), '● LIVE  1,284명 시청 중', font=f, fill=(255, 60, 60))
    d.text((W - 260, 8), 'KURO LIVE', font=f, fill=(180, 120, 255))
    d.rectangle([W - 220, H_ - 160, W - 20, H_ - 20], fill=(40, 40, 48), outline=(180, 120, 255), width=3)
    d.text((W - 120, H_ - 90), 'CAM', font=fb, fill=(200, 200, 210), anchor='mm')

def chat_tex(im, d):
    W, H_ = im.size; f = ImageFont.truetype(FK, 24)
    d.rectangle([0, 0, W, H_], fill=(18, 18, 24)); d.text((14, 10), '채팅', font=ImageFont.truetype(FK, 30), fill=(255, 255, 255))
    nick = ['별빛곰', '야식왕', '초코우유', '밤샘러', '구름이', '라면킹', '하늘색', '도토리']
    msg = ['ㅋㅋㅋㅋㅋ', '오늘 방송 레전드', '방금 거 다시요', '안녕하세요~', '와 이걸 잡네', '구독 눌렀어요', 'ㅎㅇㅎㅇ', '천재인가']
    rr = random.Random(3)
    for i in range(14):
        y = 60 + i * 40; n = rr.choice(nick)
        d.text((14, y), n, font=f, fill=(rr.randint(120, 255), rr.randint(120, 255), rr.randint(120, 255)))
        d.text((150, y), rr.choice(msg), font=f, fill=(230, 230, 236))

def dash_tex(im, d):
    W, H_ = im.size; f = ImageFont.truetype(FK, 26)
    d.rectangle([0, 0, W, H_], fill=(14, 16, 22))
    d.text((14, 10), '방송 대시보드', font=ImageFont.truetype(FK, 30), fill=(255, 255, 255))
    for i, (k, v) in enumerate((('시청자', '1,284'), ('팔로워', '+57'), ('후원', '32,000 KURO코인'), ('방송 시간', '02:14:37'))):
        d.text((20, 70 + i * 50), k, font=f, fill=(160, 160, 180)); d.text((220, 70 + i * 50), v, font=f, fill=(120, 255, 160))
    pts = [(20 + i * 30, H_ - 40 - 80 * abs(math.sin(i * .5)) - i * 4) for i in range(15)]
    d.line(pts, fill=(180, 120, 255), width=4)

def alert_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(40, 10, 70)); d.rectangle([6, 6, W - 7, H_ - 7], outline=(255, 210, 60), width=6)
    d.text((W / 2, H_ * .35), '★ 야식왕 님 후원! ★', font=ImageFont.truetype(FK, 54), fill=(255, 230, 120), anchor='mm')
    d.text((W / 2, H_ * .72), '10,000 KURO코인  "오늘도 화이팅"', font=ImageFont.truetype(FK, 38), fill=(255, 255, 255), anchor='mm')

def streamer(rt):
    X0, X1, Y0, Y1, H = -2, 2, -1.75, 1.75, 2.6
    box('floor', (4, 3.5, .04), (0, 0, -.02), mat('SR_Floor', 0xffffff, 0, .5, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg', nstr=.4), rt)
    from kit import uv_box; uv_box(rt.children[-1], 1.5)
    box('ceiling', (4, 3.5, .04), (0, 0, H + .02), mat('SR_Ceil', 0x2a2a34, 0, .8), rt)
    wm = mat('SR_Wall', 0x2e2a3a, 0, .8)
    wall('w_back', (X0, Y1), (X1, Y1), rt, [], z1=H, m=wm, t=.12)
    wall('w_left', (X0, Y0), (X0, Y1), rt, [], z1=H, m=wm, t=.12)
    wall('w_right', (X1, Y0), (X1, Y1), rt, [(1.6, 2.8, .9, 2.0)], z1=H, m=wm, t=.12)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [(.4, 1.3, 0, 2.1)], z1=H, m=wm, t=.12)
    box('door', (.9, .05, 2.1), (-1.15, Y0 + .03, 1.05), mat('SR_Door', 0xe8e4dc, 0, .5), rt)
    box('blind', (1.2, .05, 1.1), (X1 - .03, 0, 1.45), mat('SR_Blind', 0x1a1a1e, 0, .8), rt, rot=(0, 0, PI / 2))
    # desk
    dk = node('desk', rt, (0, Y1 - .45, 0))
    box('dk_top', (1.8, .75, .04), (0, 0, .75), mat('SR_Desk', 0x18181c, 0, .3, coat=.5), dk)
    for sx in (-1, 1): box(f'dk_leg{sx}', (.06, .65, .73), (sx * .85, 0, .365), M_blackgloss(), dk)
    box('dk_strip', (1.8, .01, .02), (0, -.37, .73), glow('SR_DeskLED', 0xb050ff, 6), dk)
    scr = [('stream', stream_tex, (1280, 720)), ('chat', chat_tex, (480, 720)), ('dash', dash_tex, (600, 400))]
    for q, (nm, fn, res) in enumerate(scr):
        x, rz, w, h = ((0, 0, .72, .41), (-.66, .35, .36, .54), (.66, -.35, .5, .33))[q]
        mn = node(f'mon_{nm}', dk, (x, .15, 1.08 if q == 0 else 1.05), (0, 0, rz))
        box(f'mn_{nm}_body', (w + .03, .04, h + .03), (0, 0, 0), M_blackgloss(), mn)
        plane_uv(f'mn_{nm}_scr', w, h, (0, -.022, 0), mat(f'SR_Scr_{nm}', 0xffffff, 0, .3, emit_tex=_tex(f'sr_{nm}.jpg', res, fn), emit_s=2.2, tex=f'sr_{nm}.jpg'), mn)
        stick(f'mn_{nm}_stand', (0, .03, -h / 2), (0, .05, -(1.08 if q == 0 else 1.05) + .77), .015, M_satin(), mn, 6)
        if q == 0:
            alert = node('alert', mn, (0, -.03, .08)); plane_uv('alert_card', .46, .14, (0, 0, 0), mat('SR_Alert', 0xffffff, 0, .3, emit_tex=_tex('sr_alert.jpg', (900, 270), alert_tex), emit_s=3, tex='sr_alert.jpg'), alert)
            alert.scale = OFF
            rbox('webcam', (.1, .05, .04), (0, 0, h / 2 + .04), M_blackmatte(), mn, .015)
    rbox('keyboard', (.45, .15, .03), (0, -.15, .785), M_blackmatte(), dk, .008)
    box('kb_glow', (.43, .13, .005), (0, -.15, .802), glow('SR_KBGlow', 0x40c0ff, 3), dk)
    rbox('mouse', (.06, .1, .03), (.36, -.15, .785), M_blackmatte(), dk, .015)
    box('mousepad', (.35, .3, .003), (.38, -.13, .772), mat('SR_Pad', 0x302040, 0, .9), dk)
    torus('headset', .09, .015, (-.5, -.2, .85), M_blackmatte(), dk, 20, 8, rot=(PI / 2, 0, 0), arc=PI)
    # mic boom
    stick('mic_base', (-.75, .2, .77), (-.75, .2, 1.1), .015, M_blackmatte(), dk, 6)
    stick('mic_arm1', (-.75, .2, 1.1), (-.45, -.05, 1.3), .012, M_blackmatte(), dk, 6)
    stick('mic_arm2', (-.45, -.05, 1.3), (-.25, -.25, 1.05), .012, M_blackmatte(), dk, 6)
    cyl('mic', .035, .16, (-.25, -.27, 1.0), mat('SR_Mic', 0x1a1a1a, .5, .3), dk, 14)
    torus('pop_filter', .06, .006, (-.2, -.36, 1.0), M_blackmatte(), dk, 20, 6, rot=(PI / 2, 0, -.6))
    # ring light
    rl = node('ringlight', rt, (1.3, .6, 0))
    stick('rl_stand', (0, 0, 0), (0, 0, 1.5), .015, M_blackmatte(), rl, 6)
    for a in range(3): stick(f'rl_leg{a}', (0, 0, .3), (.3 * math.cos(a * 2.1), .3 * math.sin(a * 2.1), 0), .01, M_blackmatte(), rl, 4)
    torus('rl_ring', .22, .025, (0, 0, 1.6), glow('SR_Ring', 0xfff4e8, 6), rl, 32, 8, rot=(PI / 2, 0, .9))
    # gaming chair
    gc = exec_chair('gaming_chair', rt, (0, .35, 0), PI, 0x1a1410, 1.4)
    for sx in (-1, 1): box(f'gc_bolster{sx}', (.06, .1, .7), (sx * .26, .3, 1.0), mat('SR_ChairRed', 0xc81e30, 0, .4), gc)
    rbox('gc_pillow', (.3, .1, .14), (0, .25, 1.55), mat('SR_ChairRed', 0xc81e30, 0, .4), gc, .04)
    # acoustic foam on the back wall above the desk and on the left wall
    foam = mat('SR_Foam', 0x2a2a30, 0, .95)
    for i in range(6):
        for j in range(3):
            box(f'foam_b{i}{j}', (.28, .05, .28), (-.75 + i * .3, Y1 - .085, 1.6 + j * .3), foam, rt, rot=(0, (i + j) % 2 * PI / 2, 0))
            box(f'foam_l{i}{j}', (.05, .28, .28), (X0 + .085, -.75 + i * .3, 1.2 + j * .3), mat('SR_Foam2', 0x5a2a7a, 0, .95), rt)
    # neon sign, shelf, bean bag
    sign('sr_neon', ['KURO LIVE'], 1.2, .35, (X0 + .07, .0, 2.25), (16, 8, 26), (255, 80, 220), rt, rot=(0, 0, PI / 2), res=(700, 200), emit=6)
    for r_ in range(3):
        box(f'shelf{r_}', (.25, 1.0, .02), (X1 - .2, -.9, 1.1 + r_ * .35), M_walnut(), rt)
        for q in range(5):
            cyl(f'fig{r_}_{q}', .035, .12, (X1 - .2, -1.3 + q * .2, 1.18 + r_ * .35), mat(f'SR_Fig{q}', (0xf05050, 0x50a0f0, 0xf0d050, 0x60d080, 0xd070f0)[q], 0, .3, coat=.6), rt, 10)
            sphere(f'fighead{r_}_{q}', .03, (X1 - .2, -1.3 + q * .2, 1.27 + r_ * .35), mat('SR_FigHead', 0xf2d8c0, 0, .5), rt, 10, 6)
    sphere('beanbag', .4, (1.3, -1.1, .3), mat('SR_Bean', 0x3a6ad8, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=1), rt, 24, 12, scale=(1, 1, .7))
    rbox('rug', (1.6, 1.2, .01), (0, .1, .005), mat('SR_Rug', 0x3a2a4a, 0, .95), rt, .005)
    oa = node('onair', rt, (-1.15, Y0 + .07, 2.3))
    box('oa_box', (.4, .08, .14), (0, 0, 0), M_blackmatte(), oa)
    lit = node('oa_lit', oa); sign('sr_onair', ['ON AIR'], .36, .11, (0, .042, 0), (200, 20, 20), (255, 255, 255), lit, rot=(0, 0, PI), res=(400, 120), emit=5)
    lit.scale = OFF
    ledA = node('led_pink', rt); ledB = node('led_blue', rt)
    for nm_, g_, c in (('a', ledA, 0xff40c0), ('b', ledB, 0x40a0ff)):
        for q, (a, b) in enumerate((((X0 + .05, Y0 + .05, H - .05), (X0 + .05, Y1 - .05, H - .05)), ((X0 + .05, Y1 - .05, H - .05), (X1 - .05, Y1 - .05, H - .05)), ((X1 - .05, Y1 - .05, H - .05), (X1 - .05, Y0 + .05, H - .05)))):
            stick(f'led{nm_}{q}', a, b, .012, glow(f'SR_LED{nm_}', c, 10), g_, 4)
    ledB.scale = OFF
    lights = node('lights', rt)
    cyl('ceil_lamp', .4, .03, (0, 0, H - .02), glow('SR_Lamp', 0xfff0e0, 14), lights, 24)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(lit, 'onair', 'scale', [(0, OFF)] + [(t, (1, 1, 1) if int(t * 2) % 2 == 0 else OFF) for t in [i / 4 for i in range(1, 16)]] + [(D_, OFF2)])
    clip(ledA, 'onair', 'scale', [(0, (1, 1, 1)), (2.0, (1, 1, 1)), (2.05, OFF), (D_, OFF2)])
    clip(ledB, 'onair', 'scale', [(0, OFF), (2.0, OFF), (2.05, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(alert, 'donation', 'scale', [(0, OFF), (.5, OFF), (.8, (1.15, 1.15, 1.15)), (.95, (1, 1, 1)), (3.2, (1, 1, 1)), (3.5, OFF), (D_, OFF2)])
    return rt

for f in (rest_stop, streamer): f.keep_origin = True
ASSETS = {'ka_set_rest_stop': rest_stop, 'ka_set_streamer': streamer}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
