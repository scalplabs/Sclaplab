"""Walk-in set: Korean metro car interior (one car, about 18 x 3.1 m), built to shoot inside with a camera.
Long bench seats with seat dividers, stainless poles and grab bars, rows of hanging hand straps, four pairs of sliding doors with
LED strips and door-side route maps, LED destination displays and in-car screens, ad frames, priority seats, wheelchair space,
gangway doors at both ends, ceiling light strips and AC ducts, windows with a dark tunnel outside and passing tunnel lights.
Clips: 'ride' (straps sway, tunnel lights stream past), 'open' (doors slide open), 'illuminate'.
Car runs along x; faces -y.  All names fictional (KURO).  run: python3 a_set_subway_car.py"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, text_mesh, M_chrome, M_satin, M_blackgloss, M_blackmatte)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv

PI = math.pi
L, W, H = 18.0, 3.1, 2.3
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OFF = (.001, .001, .001)
DOORS = (-6.3, -2.1, 2.1, 6.3)

def M_body(): return mat('SC_Body', 0xe8eaec, .3, .4)
def M_steel(): return mat('SC_Steel', 0xd8dcdf, 1, .18)
def M_floor(): return mat('SC_Floor', 0x8a8c8e, 0, .6, ntex='concrete_nrm.jpg', nstr=.3)
def M_seat(): return mat('SC_Seat', 0x2a6ac8, 0, .5, ntex='fabric_gray_nrm.jpg', nstr=.6)
def M_prio(): return mat('SC_Prio', 0xd84a5a, 0, .5, ntex='fabric_gray_nrm.jpg', nstr=.6)
def M_glass(): return mat('SC_Glass', 0x1a2026, .3, .03, coat=1, transm=.3, alpha=.7)
def M_light(): return mat('SC_Light', 0xf8fbff, 0, .2, emit=0xf4f8ff, emit_s=7)

def route_tex(im, d):
    W_, H_ = im.size; d.rectangle([0, 0, W_, H_], fill=(250, 250, 248))
    d.line([(60, H_ / 2), (W_ - 60, H_ / 2)], fill=(40, 160, 70), width=14)
    names = ['시청', '을지로', 'KURO역', '동대문', '성수', '강변', '잠실', '선릉', '강남', '교대']
    for i, n in enumerate(names):
        x = 60 + i * (W_ - 120) / (len(names) - 1)
        d.ellipse([x - 16, H_ / 2 - 16, x + 16, H_ / 2 + 16], fill=(255, 255, 255), outline=(40, 160, 70), width=6)
        d.text((x, H_ / 2 + (44 if i % 2 else -44)), n, font=ImageFont.truetype(FK, 28), fill=(30, 30, 30), anchor='mm')
    d.text((W_ / 2, 30), 'LINE 2   KURO METRO', font=ImageFont.truetype(FB, 28), fill=(40, 160, 70), anchor='mm')

def led_tex(im, d):
    W_, H_ = im.size; d.rectangle([0, 0, W_, H_], fill=(8, 8, 8))
    d.text((20, H_ / 2), '이번 역은  KURO역  입니다', font=ImageFont.truetype(FK, int(H_ * .6)), fill=(255, 120, 30), anchor='lm')

def screen_tex(im, d):
    W_, H_ = im.size; d.rectangle([0, 0, W_, H_], fill=(20, 40, 90)); d.rectangle([0, 0, W_, 70], fill=(40, 160, 70))
    d.text((W_ / 2, 35), '다음 역  KURO역', font=ImageFont.truetype(FK, 40), fill=(255, 255, 255), anchor='mm')
    d.text((W_ / 2, H_ / 2 + 30), 'KURO  STATION', font=ImageFont.truetype(FB, 64), fill=(255, 255, 255), anchor='mm')
    d.text((W_ / 2, H_ - 50), '내리실 문은 오른쪽입니다', font=ImageFont.truetype(FK, 34), fill=(255, 220, 120), anchor='mm')

def ad_tex(k):
    def f(im, d):
        W_, H_ = im.size; cols = [(240, 90, 60), (40, 120, 220), (60, 170, 110), (250, 200, 60), (160, 80, 200)]
        c = cols[k % 5]; d.rectangle([0, 0, W_, H_], fill=c)
        d.rectangle([30, 30, W_ - 30, H_ * .6], fill=tuple(min(255, v + 60) for v in c))
        d.text((W_ / 2, H_ * .75), ['KURO 치킨', 'KURO 영어', 'KURO 은행', 'KURO 성형외과', 'KURO 쇼핑'][k % 5], font=ImageFont.truetype(FK, 56), fill=(255, 255, 255), anchor='mm')
        d.text((W_ / 2, H_ * .88), '1588-0000', font=ImageFont.truetype(FB, 30), fill=(255, 255, 255), anchor='mm')
    return f

def subway_car(rt):
    hw = W / 2
    box('floor', (L, W, .06), (0, 0, -.03), M_floor(), rt)
    box('floor_strip', (L, .4, .062), (0, 0, -.029), mat('SC_FloorStrip', 0x6a6c70, 0, .6), rt)
    box('ceiling', (L, W - .6, .04), (0, 0, H + .02), M_body(), rt)
    for s in (-1, 1):
        # curved roof sides
        for k in range(4):
            a = k / 4 * PI / 2
            box(f'roof_curve{s}{k}', (L, .32, .04), (0, s * (hw - .3 + .3 * math.sin(a + PI / 8) - .15), H - .3 + .3 * math.cos(a + PI / 8) + .02), M_body(), rt, rot=(s * (a + PI / 8), 0, 0))
        # side wall pieces between doors (below windows / above windows), windows
        xs = [-L / 2] + [d + sgn * .7 for d in DOORS for sgn in (-1, 1)] + [L / 2]
        for i in range(0, len(xs), 2):
            a_, b_ = xs[i], xs[i + 1]; c = (a_ + b_) / 2; w = b_ - a_
            box(f'wall_low{s}{i}', (w, .06, .95), (c, s * hw, .475), M_body(), rt)
            box(f'wall_top{s}{i}', (w, .06, .35), (c, s * hw, H - .175), M_body(), rt)
            box(f'window{s}{i}', (w - .3, .02, .95), (c, s * (hw + .01), 1.42), M_glass(), rt)
            for k in range(int(w / 1.6) + 1):
                box(f'win_post{s}{i}{k}', (.08, .07, .95), (a_ + .15 + k * (w - .3) / max(1, int(w / 1.6)), s * hw, 1.42), M_body(), rt)
            # bench seat
            prio = (i == 0 or i == len(xs) - 2)
            sm = M_prio() if prio else M_seat()
            rbox(f'seat{s}{i}', (w - .3, .48, .1), (c, s * (hw - .3), .44), sm, rt, .03, 3)
            rbox(f'seat_back{s}{i}', (w - .3, .1, .45), (c, s * (hw - .08), .72), sm, rt, .04, 3, rot=(s * -.12, 0, 0))
            rbox(f'seat_base{s}{i}', (w - .3, .42, .38), (c, s * (hw - .25), .2), M_steel(), rt, .01)
            nseat = 7 if not prio else 3
            for k in range(1, nseat):
                x = a_ + .15 + k * (w - .3) / nseat
                box(f'seat_line{s}{i}{k}', (.01, .45, .005), (x, s * (hw - .3), .495), mat('SC_SeatLine', 0x1a4a9a, 0, .5), rt)
            for e in (a_ + .17, b_ - .17):
                tube(f'divider{s}{i}{e:.1f}', [(e, s * (hw - .05), .5), (e, s * (hw - .55), .5), (e, s * (hw - .55), .95), (e, s * (hw - .05), 1.15)], .02, M_steel(), rt, 10)
            # luggage rack
            box(f'rack{s}{i}', (w - .3, .3, .02), (c, s * (hw - .2), 1.95), mat('SC_Rack', 0xb8bcc0, .8, .3), rt)
            # ads above windows
            plane_uv(f'ad{s}{i}', .9, .3, (c, s * (hw - .035), 2.05), mat(f'SC_Ad{(i + (s > 0)) % 5}', 0xffffff, 0, .4, tex=_tex(f'sc_ad{(i + (s > 0)) % 5}.jpg', (600, 200), ad_tex((i + (s > 0)) % 5))), rt, rot=(0, 0, 0 if s > 0 else PI))
        # grab bar along each side
        stick(f'grab{s}', (-L / 2 + .2, s * (hw - .55), 1.85), (L / 2 - .2, s * (hw - .55), 1.85), .016, M_steel(), rt, 10)
    # doors
    doors = []
    for i, dx in enumerate(DOORS):
        for s in (-1, 1):
            box(f'door_frame_t{i}{s}', (1.4, .08, .12), (dx, s * hw, 1.94), M_body(), rt)
            box(f'door_led{i}{s}', (1.3, .02, .03), (dx, s * (hw - .05), 1.88), mat('SC_DoorLED', 0xff4a2a, 0, .2, emit=0xff4a2a, emit_s=4), rt)
            plane_uv(f'route{i}{s}', .9, .35, (dx, s * (hw - .045), 2.1), mat('SC_Route', 0xffffff, 0, .4, tex=_tex('sc_route.jpg', (1200, 300), route_tex)), rt, rot=(0, 0, 0 if s > 0 else PI))
            for k in (-1, 1):
                dg = node(f'door{i}{s}{k}', rt, (dx + k * .33, s * (hw + .02), 0))
                box(f'door_leaf{i}{s}{k}', (.64, .04, 1.88), (0, 0, .94), M_body(), dg)
                box(f'door_win{i}{s}{k}', (.4, .045, .9), (0, 0, 1.35), M_glass(), dg)
                box(f'door_edge{i}{s}{k}', (.03, .05, 1.88), (-k * .31, 0, .94), M_blackmatte(), dg)
                doors.append((dg, k))
            stick(f'door_pole{i}{s}', (dx - .75, s * (hw - .35), 0), (dx - .75, s * (hw - .35), H), .018, M_steel(), rt, 10)
            stick(f'door_pole2{i}{s}', (dx + .75, s * (hw - .35), 0), (dx + .75, s * (hw - .35), H), .018, M_steel(), rt, 10)
        stick(f'center_pole{i}', (dx, 0, 0), (dx, 0, H), .018, M_steel(), rt, 10)
    # straps
    straps = []
    for s in (-1, 1):
        for i in range(44):
            x = -L / 2 + .4 + i * (L - .8) / 43
            if any(abs(x - d) < .75 for d in DOORS): continue
            g = node(f'strap{s}_{i}', rt, (x, s * (hw - .55), 1.85))
            box(f'strap_band{s}_{i}', (.03, .006, .2), (0, 0, -.1), mat('SC_Strap', 0xf2f2ee, 0, .6), g)
            torus(f'strap_ring{s}_{i}', .055, .011, (0, 0, -.26), mat('SC_Ring', 0xf2c21a if (i % 5 == 0) else 0xf4f4f0, 0, .4), g, 24, 8, rot=(PI / 2, 0, 0))
            straps.append(g)
    # ceiling: light strips, AC ducts, LED displays, screens
    lights = node('lights', rt)
    for s in (-1, 1):
        box(f'light_strip{s}', (L - .6, .18, .02), (0, s * .55, H - .02), M_light(), lights)
        box(f'duct{s}', (L - .6, .5, .06), (0, s * .95, H - .04), M_body(), rt)
        for k in range(30): box(f'vent{s}{k}', (.3, .02, .005), (-L / 2 + .6 + k * .58, s * .95, H - .072), M_blackmatte(), rt)
    for k, x in enumerate((-4.2, 0, 4.2)):
        rbox(f'led_box{k}', (1.2, .1, .14), (x, 0, H - .1), M_blackmatte(), rt, .01)
        for side in (-1, 1):
            plane_uv(f'led{k}{side}', 1.14, .1, (x, side * .052, H - .1), mat('SC_LED', 0xffffff, 0, .2, tex=_tex('sc_led.jpg', (1140, 100), led_tex), emit_tex=True, emit=0xffffff, emit_s=2.5), rt, rot=(0, 0, 0 if side < 0 else PI))
    for i, dx in enumerate(DOORS):
        for s in (-1, 1):
            rbox(f'scr_box{i}{s}', (.62, .06, .36), (dx, s * (hw - .25), H - .25), M_blackgloss(), rt, .01)
            plane_uv(f'scr{i}{s}', .58, .32, (dx, s * (hw - .25) - s * .031, H - .25), mat('SC_Screen', 0xffffff, 0, .2, tex=_tex('sc_screen.jpg', (640, 360), screen_tex), emit_tex=True, emit=0xffffff, emit_s=1.4), rt, rot=(0, 0, PI if s < 0 else 0))
    # end walls with gangway doors
    for s in (-1, 1):
        box(f'end_wall_l{s}', (.06, (W - 1.0) / 2, H), (s * L / 2, -(W + 1.0) / 4, H / 2), M_body(), rt)
        box(f'end_wall_r{s}', (.06, (W - 1.0) / 2, H), (s * L / 2, (W + 1.0) / 4, H / 2), M_body(), rt)
        box(f'end_top{s}', (.06, 1.0, H - 1.95), (s * L / 2, 0, (H + 1.95) / 2), M_body(), rt)
        box(f'gangway_door{s}', (.04, .96, 1.94), (s * (L / 2 + .01), 0, .97), M_body(), rt)
        box(f'gangway_win{s}', (.045, .5, .9), (s * (L / 2 + .01), 0, 1.35), M_glass(), rt)
        plane_uv(f'car_no{s}', .4, .15, (s * (L / 2 - .035), 0, 2.05), mat('SC_CarNo', 0xffffff, 0, .4, tex=_tex('sc_carno.jpg', (400, 150), lambda im, d: (d.rectangle([0, 0, 400, 150], fill=(40, 160, 70)), d.text((200, 75), '2-3', font=ImageFont.truetype(FB, 80), fill=(255, 255, 255), anchor='mm')))), rt, rot=(0, 0, PI / 2 * -s))
    # tunnel outside: dark walls + streaming lights
    for s in (-1, 1): box(f'tunnel{s}', (L + 40, .1, 4), (0, s * (hw + 1.2), 1.5), mat('SC_Tunnel', 0x1a1a1c, 0, .9, tex='concrete_col.jpg'), rt)
    tl = node('tunnel_lights', rt)
    for s in (-1, 1):
        for k in range(12): box(f'tlamp{s}{k}', (.6, .05, .08), (-L / 2 - 20 + k * 5, s * (hw + 1.1), 2.0), mat('SC_TunnelLamp', 0xfff0c8, 0, .2, emit=0xffe0a0, emit_s=20), tl)
    D = 4.0
    for i, g in enumerate(straps):
        ph = (i % 7) * .3
        clip(g, 'ride', 'rotation_euler', [(t, (0, .12 * math.sin(t * 2.4 + ph), 0)) for t in [k * .25 for k in range(17)]])
    clip(tl, 'ride', 'location', [(0, (0, 0, 0)), (D, (-20, 0, 0))], linear=True)
    for dg, k in doors:
        p0 = tuple(dg.location); p1 = (p0[0] + k * .62, p0[1], p0[2])
        clip(dg, 'open', 'location', [(0, p0), (.6, p0), (1.6, p1), (D, p1)])
    clip(lights, 'illuminate', 'scale', [(0, (1, 1, 1)), (D, (1, 1, 1))])

subway_car.keep_origin = True
ASSETS = {'ka_set_subway_car': subway_car}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
