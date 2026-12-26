"""Sets: an airport baggage-claim hall and a police detective squad room.
ka_set_baggage_claim: KURO 국제공항 arrivals baggage claim (22 x 14 m): an oval carousel with sloped steel plates and
  suitcases, a flight info screen over it, luggage trolleys in a rack, a customs exit with frosted doors, column
  advertising, and floor guide strips.  Clips: 'illuminate', 'carousel' (suitcases ride around), 'screen' (belt number
  and flight change), 'doors' (customs doors slide open).
ka_set_squad_room: KURO 경찰서 강력팀 squad room (10 x 7 m): clustered desks with monitors and case files, an evidence
  board of photos linked with red string, a whiteboard timeline, a team leader's glass office, a holding bench with a
  cuff rail, a water dispenser and blinds.  Clips: 'illuminate', 'string' (a new string is pinned), 'blinds' (office
  blinds twist shut), 'phone' (a desk phone rings and its light blinks).
All names fictional (KURO).  run: python3 a_set_baggage_squad.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, tile_tex, exec_chair, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def oval(u, a, b):
    """stadium loop (straights along x, half length a, radius b) at fraction u -> (x, y, heading)"""
    L = 4 * a + 2 * PI * b; s = (u % 1.0) * L
    if s < 2 * a: return (-a + s, -b, 0.0)
    s -= 2 * a
    if s < PI * b: t = s / b; return (a + b * math.sin(t), -b * math.cos(t), t)
    s -= PI * b
    if s < 2 * a: return (a - s, b, PI)
    s -= 2 * a; t = s / b; return (-a - b * math.sin(t), b * math.cos(t), PI + t)

def fids_fn(k):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(10, 20, 50)); f = ImageFont.truetype(FK, 54)
        d.text((40, 30), '수하물 수취대 BAGGAGE', font=ImageFont.truetype(FK, 40), fill=(255, 210, 60))
        d.text((W - 60, 40), str(k + 3), font=ImageFont.truetype(FK, 150), fill=(255, 255, 255), anchor='ra')
        flights = (('KR 712', '도쿄'), ('KR 305', '방콕'))[k]
        d.text((40, 120), flights[0], font=f, fill=(255, 255, 255)); d.text((360, 120), flights[1], font=f, fill=(200, 220, 255))
        d.text((40, 210), '수하물 나오는 중' if k == 0 else '곧 나옵니다', font=ImageFont.truetype(FK, 40), fill=(120, 255, 140))
    return fn

def baggage_claim(rt):
    X0, X1, Y0, Y1, H = -11, 11, -7, 7, 5.0
    rr = random.Random(121)
    uv_box(box('floor', (22, 14, .04), (0, 0, -.02), mat('BG_Floor', 0xffffff, 0, .2, tex=_tex('bg_floor.jpg', (512, 512), tile_tex((214, 210, 202), (190, 186, 178), 2)), coat=.7), rt), 2.0)
    box('ceiling', (22, 14, .04), (0, 0, H + .02), mat('BG_Ceil', 0xeeeeea, .2, .6), rt)
    wm = mat('BG_Wall', 0xe8e6e0, 0, .5)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), [(8, 14, 0, 3.0)]), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.2)
    # carousel
    A, B = 4.5, 1.4
    cg = node('carousel', rt, (-2, -.5, 0))
    steel = mat('BG_Steel', 0xc8ccd0, .85, .3)
    pts = [oval(i / 96, A, B) for i in range(97)]
    for i in range(96):
        x0, y0, _ = pts[i]; x1, y1, _ = pts[i + 1]
        stick(f'cr_kerb_o{i}', (x0 * 1.18, y0 * 1.35, .45), (x1 * 1.18, y1 * 1.35, .45), .06, steel, cg, 6)
    uv_box(box('cr_base', (2 * A, 2 * B - .3, .5), (0, 0, .25), mat('BG_Base', 0x8a8e92, .6, .4), cg), 2.0)
    box('cr_island', (2 * A - .2, .6, .9), (0, 0, .45), steel, cg)
    sign('belt_no', ['3'], .5, .5, (2 * A / 2 - .3, -.31, .7), (255, 200, 40), (20, 20, 20), cg, res=(200, 200), emit=.3)
    for i in range(48):
        x, y, hd = oval(i / 48, A, B)
        box(f'cr_plate{i}', (.62, .9, .03), (x * 1.06, y * 1.12, .55), mat('BG_Plate', 0x5a5e62, .8, .35), cg, rot=(.2 * (1 if y > 0 else -1) if abs(math.sin(hd)) < .5 else 0, 0, hd))
    bags = []
    cols = (0x1a1a1a, 0xc82a2a, 0x2a5ad8, 0x3a3a3e, 0xd8b048, 0x6a2a8a, 0x2a8a6a, 0xf0f0f0)
    for i in range(22):
        u0 = i / 22 + rr.uniform(-.01, .01)
        x, y, hd = oval(u0, A, B)
        bg = node(f'bag{i}', cg, (x * 1.08, y * 1.14, .58), (0, 0, hd + rr.uniform(-.4, .4)))
        w, d_, h_ = rr.choice(((.5, .3, .7), (.42, .26, .6), (.6, .32, .45), (.36, .22, .52)))
        c = rr.choice(cols)
        rbox(f'bag{i}_body', (w, h_, d_), (0, 0, d_ / 2), mat(f'BG_Bag{c:06x}', c, .2 if c != 0xf0f0f0 else 0, .4, coat=.5), bg, .04)
        stick(f'bag{i}_handle', (-.1, h_ / 2 - .02, d_), (.1, h_ / 2 - .02, d_), .012, M_blackmatte(), bg, 4)
        if rr.random() < .5: box(f'bag{i}_tag', (.06, .02, .1), (w / 2, 0, d_ * .7), mat('BG_Tag', 0xf0d860, 0, .6), bg)
        bags.append((bg, u0))
    # info screen over the carousel
    box('fids_bez', (2.8, .12, 1.0), (-2, -.5, 2.9), M_blackgloss(), rt)
    stick('fids_rod', (-2, -.5, 3.4), (-2, -.5, H), .03, M_satin(), rt, 6)
    scr = []
    for k in range(2):
        for sy in (-1, 1):
            scr.append((plane_uv(f'fids{k}{sy}', 2.7, .92, (-2, -.5 + sy * .065, 2.9), mat(f'BG_FIDS{k}', 0xffffff, 0, .3, tex=_tex(f'bg_fids{k}.jpg', (960, 330), fids_fn(k)), emit=0xffffff, emit_s=1.2, emit_tex=True), rt, rot=(0, 0, 0 if sy < 0 else PI)), k))
    # trolleys in a rack
    for q in range(6):
        tg = node(f'trolley{q}', rt, (7.0 + q * .28, -4.5, 0))
        for sx in (-1, 1): stick(f'tr{q}_side{sx}', (sx * .25, -.4, .2), (sx * .25, .4, .25), .015, steel, tg, 4)
        box(f'tr{q}_deck', (.5, .8, .03), (0, 0, .2), steel, tg)
        stick(f'tr{q}_handle', (-.28, .45, 1.0), (.28, .45, 1.0), .02, mat('BG_TrHandle', 0x2a5ad8, 0, .4), tg, 6)
        for sx in (-1, 1): stick(f'tr{q}_up{sx}', (sx * .25, .4, .2), (sx * .25, .45, 1.0), .015, steel, tg, 4)
        for sx in (-1, 1): sphere(f'tr{q}_wheel{sx}', .06, (sx * .2, -.35, .06), M_blackmatte(), tg, 8, 6)
    sign('trolley_sign', ['카트 Trolley'], .9, .25, (7.7, -4.95, 1.5), (30, 60, 120), (255, 255, 255), rt, res=(400, 110), emit=.4)
    # customs exit with frosted sliding doors
    sign('exit_sign', ['입국장 출구 · EXIT', '세관 신고 물품이 없는 분'], 5.5, .7, (0, Y1 - .12, 3.5), (40, 130, 60), (255, 255, 255), rt, res=(1650, 210), emit=1.0)
    doors = []
    for sx in (-1, 1):
        dg = node(f'customs_door{sx}', rt, (sx * 1.5, Y1 - .05, 0))
        box(f'cd{sx}_p', (3.0, .04, 3.0), (0, 0, 1.5), mat('BG_Frost', 0xe8f0f4, 0, .3, alpha=.8), dg)
        doors.append((dg, sx))
    # columns with ads
    for k, (x, y) in enumerate(((-8, -3.5), (5, 3.5), (-8, 3.5), (5, -3.5))):
        uv_box(box(f'col{k}', (1.0, 1.0, H), (x, y, H / 2), mat('BG_Col', 0xd8d8d4, .3, .4), rt), 2.0)
        sign(f'col{k}_ad', [('KURO 면세점', 'KURO 호텔', 'KURO 렌터카', 'KURO 로밍')[k], '도착을 환영합니다'], .9, 1.6, (x, y - .51, 1.6), ((30, 30, 40), (120, 30, 50), (20, 80, 140), (40, 120, 80))[k], (255, 255, 255), rt, res=(450, 800), fs=60, emit=.8)
    for q in range(16): box(f'guide{q}', (.8, .15, .006), (-8 + q * 1.0, 4.8, .003), mat('BG_Guide', 0xf0c020, 0, .5), rt)
    lights = node('lights', rt)
    for x in (-8, -4, 0, 4, 8):
        for y in (-4, 0, 4): cyl(f'dl{x}{y}', .3, .03, (x, y, H - .03), glow('BG_Down', 0xfff8f0, 14), lights, 20)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for bg, u0 in bags:
        lk, rk = [], []; prev = None; r0 = bg.rotation_euler.z - oval(u0, A, B)[2]
        for i in range(21):
            t = i * D_ / 20; x, y, hd = oval(u0 + .14 * t / D_, A, B)
            ang = hd + r0
            if prev is not None:
                while ang - prev > PI: ang -= 2 * PI
                while ang - prev < -PI: ang += 2 * PI
            prev = ang
            lk.append((t, (x * 1.08, y * 1.14, .58))); rk.append((t, (0, 0, ang)))
        clip(bg, 'carousel', 'location', lk, linear=True); clip(bg, 'carousel', 'rotation_euler', rk, linear=True)
    for p_, k in scr:
        clip(p_, 'screen', 'scale', [(0, (1, 1, 1) if k == 0 else OFF), (2.0, (1, 1, 1) if k == 0 else OFF), (2.05, OFF if k == 0 else (1, 1, 1)), (D_, OFF2 if k == 0 else (1, 1, 1))])
        if k: p_.scale = OFF
    for dg, sx in doors:
        clip(dg, 'doors', 'location', [(0, (sx * 1.5, Y1 - .05, 0)), (.5, (sx * 1.5, Y1 - .05, 0)), (1.5, (sx * 4.4, Y1 - .05, 0)), (2.8, (sx * 4.4, Y1 - .05, 0)), (D_, (sx * 1.5, Y1 - .05, 0))])
    return rt

def evidence_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(186, 150, 106)); r = random.Random(5)
    for _ in range(1500): d.point((r.randint(0, W), r.randint(0, H_)), fill=(160, 126, 86))
    spots = [(160, 120), (480, 90), (820, 140), (300, 330), (640, 300), (960, 330), (200, 520), (560, 540), (880, 520)]
    for a, b in ((0, 1), (1, 2), (1, 4), (3, 4), (4, 5), (4, 7), (6, 7), (7, 8), (0, 3)): d.line([spots[a], spots[b]], fill=(200, 20, 20), width=4)
    for k, (x, y) in enumerate(spots):
        d.rectangle([x - 70, y - 50, x + 70, y + 60], fill=(240, 240, 236)); d.rectangle([x - 60, y - 42, x + 60, y + 38], fill=(110 + k * 8, 110, 120 - k * 5))
        d.ellipse([x - 22, y - 34, x + 22, y + 4], fill=(200, 180, 160)); d.rectangle([x - 34, y + 4, x + 34, y + 38], fill=(60, 60, 70))
        d.ellipse([x - 6, y - 60, x + 6, y - 48], fill=(220, 30, 30))
        d.text((x, y + 50), ('용의자 A', '피해자', '목격자', 'KURO 상사', '현장', '차량', '통화 기록', 'CCTV', '알리바이')[k], font=ImageFont.truetype(FK, 18), fill=(20, 20, 20), anchor='mm')

def timeline_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(250, 250, 248)); f = ImageFont.truetype(FK, 22)
    d.text((20, 14), '사건 타임라인 · 3월 14일', font=ImageFont.truetype(FK, 30), fill=(20, 40, 120))
    d.line([(40, 200), (W - 40, 200)], fill=(30, 30, 30), width=4)
    for i, (t, e) in enumerate((('21:10', '퇴근'), ('22:30', '편의점 CCTV'), ('23:05', '통화 2분'), ('23:40', '차량 이동'), ('00:20', '신고 접수'))):
        x = 60 + i * (W - 120) / 4; d.line([(x, 185), (x, 215)], fill=(30, 30, 30), width=4)
        d.text((x, 160), t, font=f, fill=(200, 30, 30), anchor='mm'); d.text((x, 250), e, font=f, fill=(30, 30, 30), anchor='mm')
    d.text((40, 320), '? 23:05 ~ 23:40 공백', font=ImageFont.truetype(FK, 30), fill=(200, 30, 30))

def squad_room(rt):
    X0, X1, Y0, Y1, H = -5, 5, -3.5, 3.5, 2.8
    rr = random.Random(123)
    uv_box(box('floor', (10, 7, .04), (0, 0, -.02), mat('SQ_Floor', 0xffffff, 0, .6, tex=_tex('sq_floor.jpg', (512, 512), tile_tex((170, 166, 156), (150, 146, 136), 4))), rt), 1.0)
    box('ceiling', (10, 7, .04), (0, 0, H + .02), mat('SQ_Ceil', 0xe8e8e4, 0, .9), rt)
    wm = mat('SQ_Wall', 0xdcd8cc, 0, .7)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), [(.8, 5.6, 1.0, 2.3)]), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(8.0, 9.2, 0, 2.2)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('win', (.02, 4.8, 1.3), (X0, -.4, 1.65), mat('SQ_Win', 0xdcecf8, 0, .03, transm=.9, alpha=.2), rt)
    for q in range(18): box(f'wblind{q}', (.04, 4.8, .012), (X0 + .08, -.4, 2.25 - q * .068), mat('SQ_Blind', 0xd8d4c8, 0, .6), rt, rot=(0, .9, 0))
    sign('sq_sign', ['KURO 경찰서 강력1팀'], 2.2, .3, (-1.0, Y1 - .07, 2.45), (20, 40, 90), (255, 255, 255), rt, res=(900, 120), emit=0)
    # desk clusters
    dm = mat('SQ_Desk', 0x9a9a92, .3, .5); top = mat('SQ_Top', 0x6a5a48, 0, .5, tex='wood_dark_col.jpg')
    phone_light = None; phone = None
    for ci, (cx, cy) in enumerate(((-2.2, -1.2), (1.0, -1.2))):
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = cx + sx * .8, cy + sy * .4
                box(f'd{ci}{sx}{sy}', (1.5, .75, .72), (x, y, .36), dm, rt)
                box(f'd{ci}{sx}{sy}_top', (1.52, .77, .03), (x, y, .735), top, rt)
                rbox(f'd{ci}{sx}{sy}_mon', (.5, .03, .32), (x, y - sy * .2, 1.0), M_blackgloss(), rt, .01)
                box(f'd{ci}{sx}{sy}_scr', (.47, .002, .29), (x, y - sy * .2 + sy * .017, 1.0), glow('SQ_Scr', 0x9ab4d8, 1.2), rt)
                stick(f'd{ci}{sx}{sy}_arm', (x, y - sy * .22, .75), (x, y - sy * .22, .84), .02, M_satin(), rt, 6)
                for q in range(rr.randint(2, 5)): rbox(f'd{ci}{sx}{sy}_file{q}', (.24, .32, .025), (x - .45 + rr.uniform(-.05, .05), y + sy * .1, .76 + q * .026), mat(f'SQ_File{q % 3}', (0xd8c890, 0x5a7ab0, 0xd8d4c8)[q % 3], 0, .7), rt, .003, rot=(0, 0, rr.uniform(-.2, .2)))
                cyl(f'd{ci}{sx}{sy}_mug', .04, .1, (x + .5, y + sy * .15, .75), mat(f'SQ_Mug{(ci + sx) % 3}', (0xf4f4f0, 0x1a1a1a, 0xc82a2a)[(ci + sx) % 3], 0, .3, coat=.5), rt, 12)
                exec_chair(f'd{ci}{sx}{sy}_ch', rt, (x, y + sy * .75, 0), 0 if sy > 0 else PI)
                if ci == 1 and sx > 0 and sy < 0:
                    phone = node('desk_phone', rt, (x + .3, y + .1, .75))
                    rbox('ph_base', (.2, .22, .06), (0, 0, .03), M_blackmatte(), phone, .02)
                    rbox('ph_hand', (.05, .22, .05), (-.06, 0, .08), M_blackmatte(), phone, .02)
                    phone_light = node('ph_light', phone, (.06, -.08, .065))
                    box('ph_light_b', (.03, .02, .006), (0, 0, 0), glow('SQ_Red', 0xff3030, 20), phone_light)
    # evidence board and timeline on the back wall
    plane_uv('evidence', 2.6, 1.5, (2.6, Y1 - .078, 1.6), mat('SQ_Cork', 0xffffff, 0, .8, tex=_tex('sq_evidence.jpg', (1120, 640), evidence_fn)), rt)
    box('evidence_frame', (2.7, .012, 1.6), (2.6, Y1 - .066, 1.6), M_walnut(), rt)
    new_str = node('new_string', rt, (1.671, Y1 - .085, 2.069))
    stick('new_string_s', (0, 0, 0), (1.672, 0, -.938), .005, mat('SQ_String', 0xd81a1a, 0, .5), new_str, 4)
    plane_uv('timeline', 2.2, .9, (-1.4, Y1 - .07, 1.5), mat('SQ_Timeline', 0xffffff, 0, .4, tex=_tex('sq_timeline.jpg', (880, 360), timeline_fn)), rt)
    # team leader office (glass box in the corner) with blinds
    gl = mat('SQ_Glass', 0xeef4f8, 0, .03, transm=.95, alpha=.18, double=True)
    box('off_glass_f', (3.0, .02, 2.4), (X1 - 1.6, 1.0, 1.2), gl, rt); box('off_glass_s', (.02, 2.4, 2.4), (X1 - 3.1, 2.2, 1.2), gl, rt)
    for y in (1.0,): box('off_frame', (3.04, .05, .05), (X1 - 1.6, y, 2.4), M_satin(), rt)
    blinds = []
    for q in range(20):
        bl = node(f'oblind{q}', rt, (X1 - 1.6, .98, 2.3 - q * .1))
        box(f'oblind{q}_s', (2.9, .06, .004), (0, 0, 0), mat('SQ_OBlind', 0xf0eee8, 0, .6), bl); blinds.append(bl)
    exec_chair('boss_chair', rt, (X1 - 1.5, 2.9, 0), 0, 0x1a1410, 1.25)
    box('boss_desk', (1.6, .75, .75), (X1 - 1.5, 2.3, .375), M_walnut(), rt)
    sign('boss_plate', ['팀장 강 철 민'], .5, .1, (X1 - 1.5, 1.9, .82), (30, 30, 30), (240, 200, 80), rt, res=(500, 100), emit=0)
    # holding bench with cuff rail, water dispenser, filing cabinets
    box('hold_bench', (1.8, .45, .45), (-3.6, Y0 + .4, .225), mat('SQ_Bench', 0x3a4a5a, .3, .5), rt)
    stick('cuff_rail', (-4.4, Y0 + .1, .7), (-2.8, Y0 + .1, .7), .02, M_chrome(), rt, 6)
    for q in range(3): stick(f'rail_bracket{q}', (-4.3 + q * .7, Y0 + .065, .7), (-4.3 + q * .7, Y0 + .1, .7), .015, M_chrome(), rt, 4)
    torus('cuff_a', .035, .006, (-3.4, Y0 + .1, .66), M_chrome(), rt, 12, 4, rot=(PI / 2, 0, 0)); torus('cuff_b', .035, .006, (-3.32, Y0 + .1, .6), M_chrome(), rt, 12, 4, rot=(PI / 2, 0, 0))
    rbox('water_disp', (.32, .32, 1.0), (X1 - .3, -2.6, .5), mat('SQ_WD', 0xf4f4f2, 0, .3), rt, .03)
    cyl('water_bottle', .14, .4, (X1 - .3, -2.6, 1.0), mat('SQ_Bottle', 0x9ad0f0, 0, .05, transm=.6, alpha=.5), rt, 16)
    for q in range(3): box(f'cabinet{q}', (.5, .62, 1.3), (-4.6 + .0, 1.8 + q * .52, .65), mat('SQ_Cab', 0x8a8e88, .4, .5), rt)
    lights = node('lights', rt)
    for x in (-3, 0, 3):
        for y in (-1.5, 1.5): box(f'cl{x}{y}', (1.2, .3, .03), (x, y, H - .03), glow('SQ_Tube', 0xf8fcff, 9), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    new_str.scale = OFF
    clip(new_str, 'string', 'scale', [(0, OFF), (.8, OFF), (.85, (.02, 1, .02)), (2.2, (1, 1, 1)), (D_, (1, 1, 1))])
    for q, bl in enumerate(blinds):
        clip(bl, 'blinds', 'rotation_euler', [(0, (0, 0, 0)), (.5 + q * .02, (0, 0, 0)), (1.4 + q * .02, (1.45, 0, 0)), (D_, (1.45, 0, 0))])
    phone_light.scale = OFF
    clip(phone_light, 'phone', 'scale', [(i * .25, (1, 1, 1) if i % 2 == 0 else OFF) for i in range(17)])
    clip(phone, 'phone', 'rotation_euler', [(t, (0, 0, .03 * math.sin(t * 60) if (t % 1.0) < .6 else 0)) for t in [i / 20 for i in range(81)]])
    return rt

for f in (baggage_claim, squad_room): f.keep_origin = True
ASSETS = {'ka_set_baggage_claim': baggage_claim, 'ka_set_squad_room': squad_room}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
